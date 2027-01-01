"""Offline comparisons use archived samples and simulated statuses, independent of future approvals."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lab_fast_check import SOURCES, GRID, WEB, fast_check, measure, rmse, score


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def example(sheet):
    return next(e for path in SOURCES for e in read(path)["entries"]
                if e["key"].endswith(f"-{sheet:04d}:"))


class FastCheckTests(unittest.TestCase):
    def test_archived_parcel_gain_can_worsen_join(self):
        entry = example(165)
        locked = {s["neighbor"]: s["neighborAnchors"] for s in entry["seams"]
                  if s["neighbor"].endswith("-0156:")}
        t = score(entry, locked)["trials"]["rigid"]
        self.assertLess(t["held"]["after_m"], 2.)
        self.assertGreater(t["joins"]["after_m"], t["joins"]["before_m"])
        self.assertIn("join regression", t["flags"])

    def test_archived_shaw_comparison(self):
        entry = example(176)
        locked = {s["neighbor"]: s["neighborAnchors"] for s in entry["seams"]}
        t = score(entry, locked)["trials"]
        self.assertAlmostEqual(t["affine"]["held"]["after_m"], 2.80, places=2)
        self.assertEqual(t["affine"]["joins"]["count"], 12)
        self.assertFalse(t["affine"]["flags"])
        self.assertIn("local regression", t["similarity"]["flags"])

    def test_fit_excludes_held_points(self):
        entry = example(183)
        before = score(entry, {})["trials"]["affine"]
        self.assertAlmostEqual(before["held"]["after_m"], .87, places=2)
        self.assertIn("needs join evidence", before["flags"])
        held = [o for o in entry["observations"] if o["role"] == "holdout"]
        held[0]["lonLat"][0] += .0003
        checks = [(o["feature"], o["uv"], GRID.transform(*WEB.transform(*o["lonLat"]))) for o in held]
        entry["models"]["original"]["holdoutRMSE_m"] = rmse(measure(entry["anchorBefore"], checks))
        after = score(entry, {})["trials"]["affine"]
        self.assertGreater(after["held"]["after_m"], before["held"]["after_m"])
        self.assertEqual(before["trial_anchors_lat_lon"], after["trial_anchors_lat_lon"])

    def test_reject_drift(self):
        entry = example(183)
        entry["models"]["original"]["holdoutRMSE_m"] += 1
        with self.assertRaisesRegex(ValueError, "holdout score mismatch"):
            score(entry, {})

    def test_skip_protected_pending_and_changed(self):
        entry = example(183)
        a = entry["anchorBefore"]
        key = entry["key"]
        row = {"key": key, "originalAnchors": a, "currentAnchors": a, "status": "approved"}
        lock = {"key": key, "anchors": a}
        files = {"data/approved-anchors.json": {"approvals": [lock]},
                 "data/placement-tracker.json": {"entries": [row]},
                 SOURCES[0]: {"entries": []}, SOURCES[1]: {"entries": [entry]}}
        def run():
            return fast_check(files.__getitem__, [183])["sheets"][0]
        self.assertIn("skip", run())
        row["status"] = "deferred"
        with self.assertRaisesRegex(ValueError, "Approval lock"):
            run()
        files["data/approved-anchors.json"]["approvals"] = []
        row["status"] = "candidate_pending_review"
        self.assertIn("skip", run())
        row["status"] = "deferred"
        self.assertIn("trials", run())
        row["currentAnchors"] = a[::-1]
        self.assertIn("skip", run())

    def test_cli_json_no_implicit_split_or_duplicate(self):
        data = json.loads(subprocess.check_output([
            sys.executable, "-B", str(ROOT / "scripts/pipeline.py"), "fast-check",
            "183", "183", "213", "--json"], text=True))
        self.assertEqual([r["sheet"] for r in data["sheets"]], [183, 213])
        self.assertIn("skip", data["sheets"][1])
