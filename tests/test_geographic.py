import json
from pathlib import Path
import subprocess
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_coordinates import WEB, ReferenceRaster, pixel_center
from lab_geographic import BINS, error_bin, feet, measure_role, representative_geodesic


class GeographicTests(unittest.TestCase):
    def setUp(self):
        self.x, self.y = WEB.transform(-93.625, 41.59)
        # Pixel widths of two Web units and heights of three deliberately differ.
        self.raster = ReferenceRaster((120, 80), (self.x, self.y - 240, self.x + 240, self.y))

    def test_centers_edges_crop_and_axis_directions(self):
        raster = self.raster
        np.testing.assert_allclose(raster.to_web([0, 0], convention="outer-edge"), [self.x, self.y], rtol=0)
        np.testing.assert_allclose(
            raster.to_web([0, 0], convention="center-index"), [self.x + 1, self.y - 1.5], rtol=0)
        np.testing.assert_allclose(
            raster.to_web([1, 2], convention="center-index", crop_origin=[10, 4]),
            [self.x + 23, self.y - 19.5], rtol=0)
        np.testing.assert_allclose(
            raster.to_web(np.array([120, 80]) * pixel_center([4, 6], raster.size), convention="outer-edge"),
            raster.to_web([4, 6], convention="center-index"), rtol=0)
        lon, lat = raster.to_lon_lat([0, 0], convention="outer-edge")
        self.assertAlmostEqual(lon, -93.625)
        self.assertAlmostEqual(lat, 41.59)
        east, south = raster.to_lon_lat([1, 1], convention="outer-edge")
        self.assertGreater(east, lon)
        self.assertLess(south, lat)

    def test_coordinate_round_trips(self):
        points = [[0.25, 0], [19, 30], [96, 51.75]]
        options = {"convention": "center-index", "crop_origin": (3, 4)}
        for forward, inverse in ((self.raster.to_web, self.raster.from_web),
                                 (self.raster.to_grid, self.raster.from_grid)):
            np.testing.assert_allclose(inverse(forward(points, **options), **options),
                                       points, rtol=0, atol=1e-8)

    def test_known_grid_offset_and_improvement(self):
        options = {"convention": "outer-edge"}
        start = np.array([60, 40])
        grid = self.raster.to_grid(start, **options)
        dest = self.raster.from_grid(grid + [3, -4], **options)
        rows = [{"id": "synthetic corner", "source": start.tolist(), "target": dest.tolist()}]
        convention = {"source_convention": "outer-edge", "target_convention": "outer-edge"}
        result = measure_role(self.raster, rows, lambda _: [dest], **convention)
        row = result["measurements"][0]
        self.assertAlmostEqual(row["before"]["east"]["m"], 3, places=7)
        self.assertAlmostEqual(row["before"]["north"]["m"], -4, places=7)
        self.assertAlmostEqual(row["before"]["radial"]["m"], 5, places=7)
        self.assertAlmostEqual(row["improvement"]["ft"], 5 / 0.3048, places=7)
        self.assertEqual(result["before"]["error_bins_ft"]["over 10–20"], 1)
        self.assertIsNone(result["worst_regression"])
        worse = self.raster.from_grid(grid + [-3, 4], **options)
        result = measure_role(self.raster, rows, lambda _: [worse], **convention)
        self.assertAlmostEqual(result["worst_regression"]["increase"]["m"], 5, places=7)

    def test_feet_and_bins(self):
        self.assertEqual(feet(0.3048), 1)
        for upper, label, next_label in zip((2, 5, 10, 20), BINS[:-1], BINS[1:], strict=True):
            at_limit = upper * 0.3048
            self.assertEqual(error_bin(at_limit), label)
            self.assertEqual(error_bin(np.nextafter(at_limit, np.inf)), next_label)
        self.assertEqual(error_bin(0), BINS[0])
        with self.assertRaises(ValueError):
            error_bin(-1)

    def test_web_mercator_distortion_and_geodesic_cross_check(self):
        start, end = [10, 20], [110, 20]
        check = representative_geodesic(
            self.raster, start, end, source_convention="outer-edge", target_convention="outer-edge")
        web = self.raster.to_web([start, end], convention="outer-edge")
        self.assertAlmostEqual(np.linalg.norm(web[1] - web[0]), 200)
        self.assertGreater(200 / check["grid"]["m"], 1.3)
        self.assertLess(abs(check["grid"]["m"] / check["geodesic"]["m"] - 1), 0.001)

    def test_wrong_crs_invalid_extent_and_unknown_convention(self):
        extent = dict(zip(("xmin", "ymin", "xmax", "ymax"), self.raster.extent, strict=True))
        for sr in ({"wkid": 26915}, {"wkid": 102100, "latestWkid": 4326}):
            with self.assertRaisesRegex(ValueError, "EPSG:3857"):
                ReferenceRaster.from_returned_extent([120, 80], {**extent, "spatialReference": sr})
        extent["spatialReference"] = {"wkid": 102100, "latestWkid": 3857}
        self.assertEqual(ReferenceRaster.from_returned_extent([120, 80], extent), self.raster)
        for bad in (float("nan"), self.x - 1, self.x):
            with self.assertRaises(ValueError):
                ReferenceRaster.from_returned_extent([120, 80], {**extent, "xmax": bad})
        with self.assertRaises(ValueError):
            self.raster.to_web([0, 0], convention="shared-raster-pick")
        with self.assertRaises(ValueError):
            self.raster.to_web([121, 80], convention="outer-edge")

    def test_cli_reports_unavailable_reference(self):
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"), "geo", "--sheet28",
             "--reference", "/dev/null", "--json"], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertFalse(json.loads(result.stdout)["ok"])
