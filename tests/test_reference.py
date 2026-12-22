"""Regression checks for offline source identity, geometry and coverage."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from shapely.geometry import Point, box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_clipping import LINKED
from lab_reference import EditionIndex, Inputs, References, imported_mask, load_edition, quality
from reference_1891 import load as legacy_lookup


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs = References(ROOT)

    def test_union_and_distinct_historical_cutoffs(self):
        geometry = box(0, 0, 100, 100)
        faces = {"west": box(0, 0, 60, 100), "east": box(30, 0, 90, 100),
                 "exact_cutoff": box(90, 0, 91, 100), "sliver": box(97, 0, 97.5, 100),
                 "touch": box(100, 0, 101, 100)}
        regions = {key: {"mask_status": "supported",
                         "quality": {"score_state": "missing_score", "flags": []}} for key in faces}
        for edition, candidate_union in (("1891", 91.5), ("1957", 91)):
            with self.subTest(edition=edition):
                index = EditionIndex(edition, regions, faces, {})
                overlap = index.coverage(geometry)
                self.assertEqual(overlap["union_pct"], 91.5)
                self.assertEqual(overlap["candidate_union_pct"], candidate_union)
                self.assertEqual([r["region_id"] for r in overlap["regions"]],
                                 ["east", "west", "exact_cutoff", "sliver"])
                self.assertEqual(overlap["regions"][-1]["candidate"], edition == "1891")
                self.assertEqual(index.point(Point(30, 20)), ["east", "west"])

    def test_duplicate_identity_and_same_page_with_distinct_ids(self):
        inputs = Inputs(ROOT)
        layers = inputs.json("data/1891/layers.json")
        layers[1]["page"] = layers[0]["page"]
        original_read = inputs.json
        with patch.object(inputs, "json", side_effect=lambda p: layers if p.endswith("layers.json")
                          else original_read(p)):
            regions, _, _ = load_edition(inputs, "1891")
            first, second = [regions[f"1891:1:{row['id']}"] for row in layers[:2]]
            self.assertEqual(first["page"], second["page"])
            self.assertNotEqual(first["slug"], second["slug"])
            self.assertEqual(first["quality"]["score_state"], "unsupported_spline")
            self.assertEqual(second["quality"]["median_held_out_ft"], 10.44)
            layers.append({**layers[0], "id": -1})
            with self.assertRaisesRegex(ValueError, "Duplicate 1891 slug"):
                load_edition(inputs, "1891")
            layers[-1]["id"] = layers[0]["id"]
            with self.assertRaisesRegex(ValueError, "Duplicate 1891 layer"):
                load_edition(inputs, "1891")

    def test_missing_scores_and_weak_control_geometry(self):
        layer = {"id": 1, "method": "poly1", "count": 4, "size": [100, 100]}
        controls = [{"image_xy": [x, y]} for x, y in ((1, 1), (2, 2), (3, 3), (1, 2))]
        result = quality(layer, controls, None)
        self.assertEqual(result["score_state"], "missing_score")
        self.assertIsNone(result["median_held_out_ft"])
        self.assertIn("rank_deficient_affine_design", result["flags"])
        self.assertEqual(result["spatial_support"]["rank_deficient_withheld_folds"], 1)
        spline = quality({**layer, "method": "tps"}, controls, None)
        self.assertEqual(spline["score_state"], "unsupported_spline")
        exact = quality({**layer, "count": 3}, controls[1:], None)
        self.assertEqual(exact["score_state"], "three_control_affine")
        region = self.refs.editions["1957"].regions["1957:3:30357"]
        self.assertEqual(region["quality"]["max_held_out_ft"], 8331.99)
        self.assertIn("large_withheld_error_100_ft", region["quality"]["flags"])
        self.assertTrue(all(p["note"] == "" for p in region["controls"]))

    def test_invalid_or_unsupported_geometry_is_not_repaired(self):
        bowtie = {"type": "Polygon", "coordinates": [[[0, 0], [1, 1], [0, 1], [1, 0], [0, 0]]]}
        with self.assertRaises(ValueError):
            imported_mask(bowtie)
        with self.assertRaises(TypeError):
            imported_mask({"type": "Point", "coordinates": [0, 0]})
        with self.assertRaisesRegex(ValueError, "ring is not closed"):
            imported_mask({"type": "Polygon", "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 1]]]})
        inputs = Inputs(ROOT)
        masks = inputs.json("data/1957/masks.geojson")
        first, second = masks["features"][:2]
        first["geometry"] = bowtie
        second["geometry"] = {"type": "LineString", "coordinates": [[0, 0], [0, 1]]}
        original_read = inputs.json
        with patch.object(inputs, "json", side_effect=lambda p: masks if p.endswith("masks.geojson")
                          else original_read(p)):
            regions, polygons, _ = load_edition(inputs, "1957")
        states = {r["slug"]: (rid, r["mask_status"]) for rid, r in regions.items()}
        for feature, status in ((first, "invalid_geometry"), (second, "unsupported_geometry")):
            rid, actual = states[feature["properties"]["layer"]]
            self.assertEqual(actual, status)
            self.assertNotIn(rid, polygons)

    def test_split_keys_full_map_and_revised_geometry(self):
        first, main, inset = [self.refs.placement(key) for key in LINKED]
        self.assertEqual(first["full_map"], {"same_as": "ordinary"})
        self.assertLess(first["revised_1901"]["area_web_m2"], first["ordinary"]["area_web_m2"])
        for row in (main, inset):
            self.assertTrue(row["ordinary"]["region_request"].startswith("pct:"))
            self.assertEqual(row["revised_1901"]["region_request"], "full")
            self.assertNotEqual(row["full_map"]["editions"]["1957"], row["ordinary"]["editions"]["1957"])
        self.assertNotEqual(main["revised_1901"]["area_web_m2"], inset["revised_1901"]["area_web_m2"])
        extra = self.refs.placement(LINKED[1][:-1] + "b")
        self.assertEqual(extra["revised_1901"], {"status": "not_displayed"})
        with self.assertRaisesRegex(ValueError, "exact placement"):
            self.refs.placement(LINKED[1][:-1])

    def test_collection_snapshots_and_geographic_queries(self):
        result = self.refs.query()
        summary = result["summary"]
        self.assertEqual(summary["historical_combinations"], {"1891+1957": 109, "1957": 109, "neither": 42})
        self.assertEqual(summary["current_candidate_combinations"], summary["historical_combinations"])
        tracker = self.refs.inputs.json("data/placement-tracker.json")
        deferred = {(str(row["sheet"]), row["part"] or "") for row in tracker["entries"]
                    if row["status"] == "deferred"}
        archived_candidates = {(row["1901 sheet"], row["part"])
                               for row in self.refs.inputs.csv("data/1957/crosswalk.csv")
                               if row["layer ID"]}
        coverage1957 = summary["by_edition"]["1957"]
        self.assertEqual(coverage1957["new_candidate_keys"], [])
        self.assertEqual(coverage1957["lost_candidate_keys"], [])
        self.assertEqual(coverage1957["deferred_current"], len(deferred & archived_candidates))
        self.assertEqual(result["editions"]["1891"]["counts"]["masks"], 65)
        self.assertEqual(result["editions"]["1957"]["counts"]["transforms"], {"poly1": 443, "tps": 6})
        self.assertEqual(result["editions"]["1957"]["counts"]["score_states"]["scored"], 392)
        self.assertEqual(len(result["editions"]["1891"]["mask_gaps"]), 3)
        self.assertEqual(json.dumps(result, allow_nan=False), json.dumps(self.refs.query(), allow_nan=False))
        hits = self.refs.query(lon_lat=(-93.600, 41.590))
        self.assertEqual(hits["point"]["regions"], {"1891": ["1891:1:5465"], "1957": ["1957:2:31575"]})
        area = self.refs.query(bounds=(-93.602, 41.587, -93.598, 41.592))
        self.assertGreater(area["area"]["editions"]["1957"]["union_pct"], 74)
        self.assertLess(area["area"]["editions"]["1957"]["candidate_union_pct"],
                        area["area"]["editions"]["1957"]["union_pct"])
        with self.assertRaises(ValueError):
            self.refs.query(bounds=(-93.598, 41.587, -93.602, 41.592))

    def test_legacy_report_shape_and_override(self):
        report, shapes = legacy_lookup(ROOT, LINKED[1])
        self.assertEqual(set(report["placement_lookup"]), {LINKED[1]})
        row = report["placement_lookup"][LINKED[1]]
        self.assertIn("full_map_override", row)
        self.assertIn("revised_only_override", row)
        self.assertIn("page 39", shapes)
        self.assertEqual(report["counts"]["positive_overlap"], 109)
