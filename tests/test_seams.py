import json
from pathlib import Path
import subprocess
import sys
import unittest

import numpy as np
from pyproj.enums import TransformDirection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_coordinates import WEB, grid_xy
from lab_seam_replay import acquisition_region
from lab_seams import Endpoint, Seam, group_observations, measure_seam, observed_visibility

LEFT = "g02629190102:02629_02_1901-0162:"
RIGHT = "g02629190102:02629_02_1901-0171:"
NEXT = "g02629190102:02629_02_1901-0172:"


class SeamMathTests(unittest.TestCase):
    def setUp(self):
        self.origin = np.array(WEB.transform(-93.61, 41.58))
        self.axes = [[0, 0], [100, 0], [0, -200]]
        self.geometry = {key: ("full", self.anchors(self.axes)) for key in (LEFT, RIGHT)}

    def anchors(self, offsets):
        x, y = (self.origin + offsets).T
        lon, lat = WEB.transform(x, y, direction=TransformDirection.INVERSE)
        return np.column_stack((lat, lon)).tolist()

    def seam(self, a=(0.25, 0.5), b=(0.25, 0.5), line=None):
        return Seam(Endpoint(LEFT, "full", a), Endpoint(RIGHT, "full", b), line)

    def test_identical_then_offset_and_reverse(self):
        seam = self.seam()
        self.assertEqual(measure_seam(seam, self.geometry, (LEFT, RIGHT))["distance"]["m"], 0)
        offsets = np.array(self.axes) + [30, -8]
        self.geometry[RIGHT] = "full", self.anchors(offsets)
        forward = measure_seam(seam, self.geometry, (LEFT, RIGHT))
        backward = measure_seam(seam, self.geometry, (RIGHT, LEFT))
        expected = (grid_xy(self.origin + [55, -108]) - grid_xy(self.origin + [25, -100]))
        self.assertAlmostEqual(forward["east"]["m"], expected[0], places=7)
        self.assertAlmostEqual(forward["north"]["m"], expected[1], places=7)
        self.assertLess(forward["north"]["m"], 0)
        self.assertAlmostEqual(forward["distance"]["ft"], float(np.linalg.norm(expected)) / 0.3048)
        self.assertEqual(forward["distance"], backward["distance"])
        self.assertEqual(forward["east"]["m"], -backward["east"]["m"])
        self.assertEqual(forward["north"]["m"], -backward["north"]["m"])

    def test_rotated_viewer_anchors(self):
        self.geometry[RIGHT] = "full", self.anchors([[0, 0], [0, 100], [200, 0]])
        row = measure_seam(self.seam(), self.geometry, (LEFT, RIGHT))
        expected = grid_xy(self.origin + [100, 25]) - grid_xy(self.origin + [25, -100])
        self.assertAlmostEqual(row["east"]["m"], expected[0], places=7)
        self.assertAlmostEqual(row["north"]["m"], expected[1], places=7)

    def test_normal_only_ignores_along_line_displacement(self):
        line = self.seam((0.8, 0.5), (0.2, 0.5), (0.8, 0.5))
        radial = measure_seam(self.seam((0.8, 0.5), (0.2, 0.5)), self.geometry, (LEFT, RIGHT))
        cross = measure_seam(line, self.geometry, (LEFT, RIGHT))
        self.assertGreater(radial["distance"]["m"], 40)
        self.assertAlmostEqual(cross["distance"]["m"], 0, places=10)
        shifted = self.seam((0.8, 0.4), (0.2, 0.5), (0.8, 0.5))
        a = measure_seam(shifted, self.geometry, (LEFT, RIGHT))
        b = measure_seam(shifted, self.geometry, (RIGHT, LEFT))
        self.assertEqual(a["metric"], "normal_only")
        self.assertEqual(a["signed_normal"]["m"], -b["signed_normal"]["m"])
        self.assertGreater(a["distance"]["m"], 10)
        self.assertEqual(a["distance"], b["distance"])

    def test_duplicate_reciprocal_and_distinct_line_definition(self):
        first = self.seam()
        reverse = Seam(first.target, first.source)
        line = self.seam(line=(0.8, 0.5))
        groups = group_observations((s, {"id": i}) for i, s in enumerate((first, first, reverse, line)))
        group, = groups.values()
        self.assertEqual([p["id"] for _, p in group], [0, 1, 2, 3])
        self.assertEqual([p["relationship"] for _, p in group],
                         ["first", "duplicate", "reciprocal_exact", "same_endpoints_different_definition"])

    def test_hidden_pick_still_measures(self):
        seam = self.seam()
        visibility = observed_visibility(seam.source, {
            "region": "full", "mask_uv": [[0, 0], [1, 0], [1, 0.2], [0, 0.2]],
        })
        self.assertTrue(visibility["inside_source_crop"])
        self.assertFalse(visibility["inside_ordinary_static_mask"])
        self.assertIsNone(visibility["rendered_visibility"])
        self.assertEqual(measure_seam(seam, self.geometry, (LEFT, RIGHT))["distance"]["m"], 0)

    def test_missing_and_incompatible_frames(self):
        with self.assertRaisesRegex(ValueError, "Missing anchors"):
            measure_seam(self.seam(), {LEFT: self.geometry[LEFT]}, (LEFT, RIGHT))
        self.geometry[RIGHT] = "pct:10,0,90,100", self.geometry[RIGHT][1]
        with self.assertRaisesRegex(ValueError, "Incompatible crop"):
            measure_seam(self.seam(), self.geometry, (LEFT, RIGHT))
        with self.assertRaises(ValueError):
            acquisition_region({}, LEFT)
        with self.assertRaises(ValueError):
            Endpoint("162", "full", [0, 0])
        with self.assertRaisesRegex(ValueError, "nonzero direction"):
            self.seam(line=(0.25, 0.5))


class SeamReplayTests(unittest.TestCase):
    def invoke(self, peer, *options):
        return json.loads(subprocess.check_output([
            sys.executable, "-B", str(ROOT / "scripts/pipeline.py"), "seam", LEFT, peer, "--json", *options,
        ], text=True))

    def test_primary_replay(self):
        result = self.invoke(RIGHT)
        self.assertEqual(result["archive_comparison_counts"], {"matched": 9, "different": 0, "missing_value": 0})
        self.assertEqual(result["observation_counts"]["ordinary_static_exclusions"], 2)
        self.assertFalse(result["unsupported"])
        # 10.761702 m at the original positions; the 2026-12-31 corrections to 162 and 171 reduced it.
        # The archived original value is still verified by the nine matched comparisons above.
        self.assertAlmostEqual(result["observations"][0]["current"]["distance"]["m"], 3.503341, places=5)
        trial, = result["historical_summaries"].values()
        self.assertAlmostEqual(trial["rigid"]["point"]["rmse"]["m"], 5.640365, places=5)
        self.assertIsNone(trial["rigid"]["point"]["worst_regression_vs_original"])

    def test_normal_replay_and_summary(self):
        result = self.invoke(NEXT, "--summary")
        self.assertNotIn("observations", result)
        self.assertEqual(result["archive_comparison_counts"]["matched"], 7)
        self.assertEqual(result["observation_counts"]["ordinary_static_exclusions"], 2)
        self.assertEqual(len(result["observation_counts"]["recorded_directions"]), 2)
        self.assertEqual(result["current_summary"]["normal_only"]["count"], 2)
        forward, reverse = result["historical_summaries"].values()
        self.assertAlmostEqual(forward["rigid"]["normal_only"]["worst_regression_vs_original"]["increase"]["m"],
                               3.058625, places=5)
        self.assertIsNone(reverse["rigid"]["normal_only"]["worst_regression_vs_original"])
