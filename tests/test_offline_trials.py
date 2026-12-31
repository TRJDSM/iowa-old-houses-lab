"""Replay saved fixtures with simulated statuses, independent of later owner decisions."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import offline_trials as ot


def fixture(path):
    data = ot.read(path)
    if path == "data/placement-tracker.json":
        for r in data["entries"]:
            r["status"] = "approved" if ot.label(r) == "153" else "deferred"
            r["currentAnchors"] = r["originalAnchors"]
    elif path == "data/approved-anchors.json":
        data["approvals"] = [{"key": r["key"], "anchors": r["originalAnchors"]}
                             for r in fixture("data/placement-tracker.json")["entries"]
                             if r["status"] == "approved"]
    return data


class OfflineTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = ot.run(load=fixture)

    def test_archived_groups(self):
        self.assertEqual([n for n, r in self.rows.items() if "skip" in r], ["191"])
        self.assertIn("1 retained", self.rows["191"]["skip"])
        self.assertEqual(sum(len(r.get("trials", {})) for r in self.rows.values()), 52)
        self.assertAlmostEqual(self.rows["35"]["trials"]["shift"]["held"]["after_m"], 1.94, places=2)

    def test_protected_join_flags(self):
        t = self.rows["162"]["trials"]["affine"]
        self.assertLess(t["held"]["after_m"], .6)
        self.assertIn("join regression", t["flags"])
        self.assertNotIn("162", dict(ot.leads(self.rows)))

    def test_other_neighbors_are_warnings_only(self):
        t = self.rows["196"]["trials"]["shift"]
        self.assertIsNone(t["joins"])
        self.assertIn("check neighbor 190", t["flags"])
        self.assertNotIn("196", dict(ot.leads(self.rows)))

    def test_183_opposite_corners_and_mask(self):
        r = self.rows["183"]
        t = r["trials"]["affine"]
        self.assertAlmostEqual(t["held"]["after_m"], .87, places=2)
        self.assertAlmostEqual(t["walker_192_vector"]["after_m"], .76, places=2)
        self.assertIn("needs join evidence", t["flags"])
        w = r["west_edge"]
        self.assertEqual((w["original_all_corners"], w["draft_all_corners"],
                          w["neighbor_182_footprint_only"]), (0, 8, 8))

    def test_reject_changed_crop_and_pending(self):
        def load(path):
            data = fixture(path)
            if path == "data/baseline-1901.json":
                next(s for s in data["sheets"] if s["id"].endswith("0035"))["r"] = "full"
            if path == "data/placement-tracker.json":
                next(r for r in data["entries"] if ot.label(r) == "183")["status"] = "candidate_pending_review"
            return data
        rows = ot.run(["35", "183", "153", "237", "237a", "237a"], load)
        self.assertEqual([n for n, r in rows.items() if "trials" in r], ["237a"])

    def test_undetected_approved_move_fails_closed(self):
        def load(path):
            data = fixture(path)
            if path == "data/approved-anchors.json":
                data["approvals"] = []
            return data
        with self.assertRaisesRegex(ValueError, "Approval lock"):
            ot.run(["183"], load)

    def test_shared_parcel_is_not_independent(self):
        self.assertTrue(self.rows["208a"]["shared_parcel_ids"])
        self.assertNotIn("208a", dict(ot.leads(self.rows)))

    def test_same_frame_and_clipping(self):
        from PIL import Image
        def fake(key):
            color = "red" if key.endswith("0183:") else "blue"
            return Image.new("RGB", (600, 707), color)
        im = ot.panels(self.rows["183"], fake, fixture)
        # Same sample inside the 182 raw scan and the 183 draft, outside original 183.
        x, y = 10 + 66 * 4, 40 + 282 * 4 - 900
        self.assertEqual(im.getpixel((x, y)), (0, 0, 255))
        self.assertEqual(im.getpixel((x + 770, y)), (255, 0, 0))
        self.assertEqual(im.getpixel((x, y + 1040)), (226, 232, 237))
        self.assertEqual(im.getpixel((x + 770, y + 1040)), (255, 0, 0))

    def test_west_outline_challenges_but_does_not_fit_183(self):
        r = self.rows["183"]
        for trial in r["trials"].values():
            self.assertIn("E 9th outline regression vs 182", trial["flags"])
        a = r["trials"]["affine"]
        w = a["west_outline_approx"]
        self.assertEqual((round(w["before_m"]), round(w["after_m"])), (5, 15))
        self.assertEqual(len(w["regressions"]), 4)
        self.assertNotIn("183", dict(ot.leads(self.rows)))
        original = ot.read("docs/runs/20261231-offline-trials/183.json")["trials"]["affine"]
        for p, q in zip(a["trial_anchors_lat_lon"], original["trial_anchors_lat_lon"]):
            for x, y in zip(p, q):
                self.assertAlmostEqual(x, y, places=8)


class OneSheetCheckpoint(unittest.TestCase):
    def test_private_receipt_reuses_exact_inputs_and_refuses_stale(self):
        import contextlib
        import io
        import json
        import tempfile
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            root = folder / "repo"
            (root / "scripts").mkdir(parents=True)
            for p in ("offline_trials.py", "lab_fast_check.py", "lab_coordinates.py", "lab_transform.py"):
                (root / "scripts" / p).write_text(p)
            control = root / "control.json"
            control.write_text('{"v":1}')
            result = folder / "sheet.json"

            def run(names, load):
                self.assertEqual(names, ["226"])
                return {"226": {"skip": str(load("control.json")["v"])}}

            with patch.object(ot, "ROOT", root), patch.object(ot, "run", side_effect=run) as replay:
                packet, reused = ot.checkpoint_one("226", result)
                self.assertFalse(reused)
                original = result.read_bytes()
                self.assertEqual(ot.checkpoint_one("226", result), (packet, True))
                self.assertEqual(replay.call_count, 1)
                self.assertFalse(packet["release_authorized"])
                with self.assertRaisesRegex(ValueError, "inputs changed"):
                    ot.checkpoint_one("227", result)
                with self.assertRaisesRegex(ValueError, "outside"):
                    ot.checkpoint_one("226", root / "result.json")
                control.write_text('{"v":2}')
                with self.assertRaisesRegex(ValueError, "inputs changed"):
                    ot.checkpoint_one("226", result)
                self.assertEqual(original, result.read_bytes())
                self.assertEqual(replay.call_count, 1)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    ot.print_checkpoint(packet, False)
                self.assertIn("STOP", out.getvalue())
