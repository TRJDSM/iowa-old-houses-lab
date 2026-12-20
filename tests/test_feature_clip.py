"""Geometric clipping cases and replay regression checks."""
from pathlib import Path
import json
import subprocess
import sys
import unittest

from shapely.geometry import LineString, Point, box, mapping

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from feature_clip import MAY, measure


def report(geometry, *, region="full", mask=None, frame="full-source-uv", states=None):
    spec = {"key": MAY, "region": region, "frame": frame, "geometry": mapping(geometry),
            "feature": "synthetic mark", "provenance": "test drawing", "uncertainty": "synthetic"}
    sheet = {"id": MAY[:-1], "r": region, "k": mask}
    return measure(spec, sheet, states or {})


class FeatureClipTests(unittest.TestCase):
    def test_full_retention_with_recorded_null(self):
        result = report(box(.1, .2, .3, .4), states={"loaded": {"retained": None}})
        for stage in (result["crop"], result["static"], result["pbx_states"]["loaded"]["result"]):
            self.assertEqual(stage["status"], "fully retained")
            self.assertAlmostEqual(stage["retained"], .04)
            self.assertEqual(stage["excluded"], 0)

    def test_boundary_crossing_at_all_stages(self):
        result = report(box(.1, .25, .6, .5), region="pct:20,0,60,100",
                        mask=[(.25, 0), (1, 0), (1, 1), (.25, 1)],
                        states={"trim": {"retained": {"x": .5, "y": 0, "w": .5, "h": 1}}})
        for row, fraction in ((result["crop"], .8), (result["static"], .5),
                              (result["pbx_states"]["trim"]["result"], .2)):
            self.assertEqual(row["status"], "partially clipped")
            self.assertAlmostEqual(row["fraction_retained"], fraction)
            self.assertAlmostEqual(row["retained"] + row["excluded"], .125)

    def test_narrow_line_converted_to_source_length(self):
        line = LineString([(.49, .21), (.51, .210001)])
        result = report(line, region="pct:10,0,80,30", frame="crop-uv",
                        states={"trim": {"retained": {"x": .5, "y": 0, "w": .5, "h": 1}}})
        row = result["pbx_states"]["trim"]["result"]
        self.assertEqual(row["status"], "partially clipped")
        self.assertAlmostEqual(row["fraction_retained"], .5)
        self.assertAlmostEqual(row["retained"], .008)

    def test_small_outbuilding_completely_removed_by_pbx(self):
        result = report(box(.005, .2, .005001, .200001),
                        states={"trim": {"retained": {"x": .01, "y": 0, "w": .99, "h": 1}}})
        self.assertEqual(result["static"]["status"], "fully retained")
        row = result["pbx_states"]["trim"]["result"]
        self.assertEqual(row["status"], "completely excluded")
        self.assertAlmostEqual(row["excluded"] / 1e-12, 1)

    def test_point_and_missing_evidence(self):
        trim = {"retained": {"x": .25, "y": 0, "w": .75, "h": 1}}
        result = report(Point(.25, .5), states={"trim": trim, "pending": {}})
        self.assertTrue(result["pbx_states"]["trim"]["result"]["included"])
        self.assertEqual(result["pbx_states"]["pending"]["result"], {"status": "unknown"})
        self.assertEqual(result["neighbor_preservation"], "unknown")
        excluded = report(Point(.1, .5), region="pct:20,0,60,100")
        self.assertFalse(excluded["crop"]["included"])
        self.assertEqual(excluded["pbx_states"]["unrecorded"]["result"]["status"], "completely excluded")

    def test_invalid_frames_and_degenerate_lines(self):
        with self.assertRaisesRegex(ValueError, "frame"):
            report(Point(.1, .1), frame="display")
        with self.assertRaisesRegex(ValueError, "valid"):
            report(LineString([(.1, .1), (.1, .1)]))

    def test_saved_examples(self):
        results = json.loads(subprocess.check_output(
            [sys.executable, "-B", "scripts/feature_clip.py", "--examples", "--json"], cwd=ROOT))
        bounds, may, street = results
        for result in results:
            self.assertEqual(result["static"]["status"], "fully retained")
            self.assertEqual(len(result["matched_starts"]), 6)
        self.assertTrue(bounds["matched_starts"][2]["clipping_changed"])
        self.assertEqual([round(s["fraction_retained"], 3)
                          for s in bounds["matched_starts"][2]["low_high_results"]], [.157, .633])
        self.assertEqual([s["included"] for s in may["matched_starts"][2]["low_high_results"]],
                         [False, True])
        self.assertEqual([s["included"] for s in street["matched_starts"][1]["low_high_results"]],
                         [True, False])


if __name__ == "__main__":
    unittest.main()
