import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
VOL1 = "g02629190101:02629_01_1901-"
VOL2 = "g02629190102:02629_02_1901-"

sys.path.insert(0, str(ROOT / "scripts"))
from lab_clipping import measure


class ClippingTests(unittest.TestCase):
    def clip(self, source, part):
        with tempfile.TemporaryDirectory() as empty:
            process = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"),
                 "clip", source, part, "--json"],
                cwd=empty, env={**os.environ, "OIH_ARCHIVE_DIR": empty},
                capture_output=True, text=True,
            )
        return process.returncode, json.loads(process.stdout)

    def test_crop_and_polygon_have_separate_denominators(self):
        result = measure("pct:25,20,50,40", [[0, 0], [.5, 0], [.5, 1], [0, 1]], [800, 1000])
        self.assertEqual(result["nominal_source_bounds_px"], [200, 200, 600, 600])
        self.assertEqual(result["retained_crop_fraction"], .5)
        self.assertEqual(result["retained_source_fraction"], .1)
        self.assertEqual(result["crop_edge_retained_fraction"],
                         {"top": .5, "right": 0, "bottom": .5, "left": 1})

    def test_sheet47_separates_static_and_revised_without_archives(self):
        code, result = self.clip(VOL1 + "0047", "")
        self.assertEqual(code, 0, result)
        self.assertIsNone(result["original_scan"]["pixels"])
        self.assertEqual(result["historical_response"]["pixels"], [2400, 2811])
        self.assertEqual(result["placement_static"]["retained_crop_fraction"], 1)
        revised = result["display_exception"]
        self.assertLess(revised["layers"]["sheet47"]["retained_crop_fraction"], 1)
        self.assertIn(VOL1 + "0065:c", revised["linked_with"])
        self.assertEqual(revised["pbx"], "disabled for these layers")
        self.assertIsNone(result["rendered_visibility"])

    def test_sheet65_parts_share_the_same_revised_layers(self):
        code_a, a = self.clip(VOL1 + "0065", "a")
        code_c, c = self.clip(VOL1 + "0065", "c")
        self.assertEqual((code_a, code_c), (0, 0), (a, c))
        self.assertNotEqual(a["placement_static"]["region"], c["placement_static"]["region"])
        layers = c["display_exception"]["layers"]
        self.assertEqual(layers, a["display_exception"]["layers"])
        self.assertEqual(set(layers), {"main", "inset"})
        self.assertTrue(all(layer["region"] == "full" for layer in layers.values()))

    def test_exclusions_distinguish_selected_and_neighbor_picks(self):
        code, result = self.clip(VOL2 + "0162", "")
        self.assertEqual(code, 0, result)
        excluded = result["historical_controls"]["excluded_picks"]
        self.assertTrue(any(p["outside_static"] for p in excluded))
        self.assertTrue(any(p["neighbor"] and p["neighbor"]["outside_static"] for p in excluded))
        self.assertIsNone(result["building_coverage"])

    def test_complementary_trial_stays_separate(self):
        code, result = self.clip(VOL1 + "0049", "")
        self.assertEqual(code, 0, result)
        self.assertEqual(result["placement_static"]["retained_crop_fraction"], 1)
        self.assertFalse(result["complementary_trial"]["applied_in_viewer"])
        self.assertEqual(result["complementary_trial"]["partner"], VOL1 + "0067:")

    def test_exact_part_required(self):
        code, result = self.clip(VOL1 + "0047", "a")
        self.assertEqual(code, 1)
        self.assertFalse(result["ok"])
