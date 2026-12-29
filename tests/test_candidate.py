import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from pyproj.enums import TransformDirection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_candidate import evaluate_controls, recommendation
from lab_candidate_replay import candidate_report, evaluate_pair
from lab_coordinates import WEB
from lab_evidence import build_index

KEY = "g02629190102:02629_02_1901-0162:"
PEER = "g02629190102:02629_02_1901-0171:"


def scores(fit, evaluation, regressions=0):
    return {
        "fit": {"rmse": {"m": fit}},
        "evaluation": ({"rmse": {"m": evaluation}, "changes_vs_original": {"worsened": regressions}}
                       if evaluation is not None else None),
    }


def advise(before, after, *, seams=(3, 0), boundaries=False, shared=False, locked=False, parcel_changes=None):
    return recommendation(before, after, seam_changes={"improved": seams[0], "worsened": seams[1]},
                          unresolved_boundaries=boundaries, shared_reference=shared, protected=locked,
                          parcel_changes=parcel_changes)


def anchors(shift=0):
    x, y = WEB.transform(-93.61, 41.59)
    return [list(reversed(WEB.transform(x + dx + shift, y + dy, direction=TransformDirection.INVERSE)))
            for dx, dy in ((0, 0), (100, 0), (0, -100))]


def control(label, role, uv, shift=10):
    x, y = WEB.transform(-93.61, 41.59)
    lonlat = WEB.transform(x + uv[0] * 100 + shift, y - uv[1] * 100, direction=TransformDirection.INVERSE)
    return {"id": label, "role": role, "uv": uv, "lon_lat": lonlat, "lineage": "synthetic parcel fabric",
            "parcel": label}


class CandidateTests(unittest.TestCase):
    def test_uniformly_beneficial_correction_and_roles(self):
        controls = [control(name, role, uv) for name, role, uv in (
            ("a", "fit", (.1, .1)), ("b", "fit", (.7, .1)), ("c", "fit", (.1, .7)),
            ("d", "selection", (.4, .2)), ("e", "evaluation", (.8, .8)),
        )]
        data = evaluate_controls(controls, {"original": {"anchors": anchors()}, "trial": {"anchors": anchors(10)}})
        orig, trial = (data["summary"][name] for name in ("original", "trial"))
        self.assertEqual(advise(orig, trial)["label"], "promising experimental candidate")
        self.assertEqual(data["support"]["roles"]["evaluation"]["outside_fit_hull"], ["e"])
        self.assertEqual(trial["selection"]["count"], 1)
        self.assertGreater(orig["fit"]["signed_bias"]["east"]["m"], 7)
        self.assertAlmostEqual(trial["evaluation"]["rmse"]["m"], 0, places=7)

    def test_local_regression_and_concentrated_gains(self):
        result = advise(scores(4, 5), scores(2, 3, regressions=1),
                        parcel_changes={"west": {"improved": 2}, "east": {"improved": 0}})
        self.assertEqual(result["label"], "further review required")
        self.assertIn("local_evaluation_regression", result["findings"])
        self.assertIn("evaluation_gains_concentrated_in_some_parcel_groups", result["findings"])

    def test_conflicting_seams_and_overfit(self):
        result = advise(scores(4, 5), scores(2, 3), seams=(3, 1))
        self.assertEqual(result["label"], "conflicting evidence")
        self.assertIn("better_evaluation_worse_seams", result["findings"])
        result = advise(scores(4, 5), scores(2, 6), seams=(0, 0))
        self.assertEqual(result["label"], "retain original")
        self.assertIn("better_fit_worse_evaluation", result["findings"])

    def test_insufficient_controls_and_unknown_boundaries(self):
        self.assertEqual(advise(scores(4, None), scores(2, None))["label"], "insufficient evidence")
        result = advise(scores(4, 5), scores(2, 3), boundaries=True)
        self.assertEqual(result["label"], "further review required")
        self.assertIn("unresolved_boundaries", result["findings"])

    def test_shared_reference_offset_mimics_improvement(self):
        # Geographic truth is the original geometry here. Both save targets displaced by a common fabric bias.
        controls = [control("a", "fit", (.1, .1)), control("b", "evaluation", (.8, .8))]
        data = evaluate_controls(controls, {"original": {"anchors": anchors()}, "trial": {"anchors": anchors(10)}})
        orig, trial = (data["summary"][name] for name in ("original", "trial"))
        self.assertLess(trial["evaluation"]["rmse"]["m"], orig["evaluation"]["rmse"]["m"])
        result = advise(orig, trial, shared=True)
        self.assertEqual(result["label"], "further review required")
        self.assertIn("shared_reference_bias_unresolved", result["findings"])

    def test_duplicated_controls_and_cross_role_leakage(self):
        a, b = control("a", "fit", (.2, .4)), control("b", "fit", (.8, .9))
        rows = [a, {**a, "id": "repeat"}, b, {**b, "id": "leak", "role": "evaluation"}]
        result = evaluate_controls(rows, {"original": {"anchors": anchors()}})
        self.assertEqual(result["summary"]["original"]["fit"]["count"], 1)
        self.assertIsNone(result["summary"]["original"]["evaluation"])
        first, second = result["duplicates"]
        self.assertFalse(first["excluded"])
        self.assertTrue(second["excluded"])
        measurement, = result["measurements"]
        self.assertEqual(measurement["source_records"], ["a", "repeat"])

    def test_approved_neighbor_remains_fixed_for_all_states(self):
        fixed = anchors()
        original = {
            "placements": {KEY: {"region": "full"}, PEER: {"region": "full", "anchors": fixed,
                           "tracker_status": "approved", "approved_lock": True}},
            "observations": [{
                "endpoints": [{"key": item, "region": "full", "uv": [.5, .5]} for item in (KEY, PEER)],
                "line_reference": None, "target_line_uv": None, "current": {},
                "occurrences": [{"recorded_direction": [KEY, PEER]}],
            }],
        }
        states = {"original": {"anchors": anchors()}, "current": {"anchors": anchors()},
                  "trial": {"anchors": anchors(10)}}
        with patch("lab_candidate_replay.pair_report", return_value=copy.deepcopy(original)):
            result = evaluate_pair(None, None, KEY, PEER, states)
        values = result["observations"][0]["candidate_results"]
        self.assertEqual(values["original"]["right_grid_xy_m"], values["trial"]["right_grid_xy_m"])
        self.assertEqual(result["placements"][PEER]["anchors"], fixed)
        self.assertTrue(result["neighbor_reliability"]["approved_lock"])
        self.assertEqual(advise(scores(4, 5), scores(2, 3), locked=True)["label"], "further review required")

    def test_historical_cases(self):
        def replay(key):
            return json.loads(subprocess.check_output(
                [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"), "evaluate", key, "--json"], text=True,
            ))

        def historical_replay(key, checkpoint):
            registries = {"data/placement-tracker.json", "data/approved-anchors.json"}

            def read(path):
                if path in registries:
                    return json.loads(subprocess.check_output(
                        ["git", "show", f"{checkpoint}:{path}"], cwd=ROOT, text=True,
                    ))
                return json.loads((ROOT / path).read_text())

            paths = subprocess.check_output(
                ["git", "ls-tree", "-r", "--name-only", checkpoint], cwd=ROOT, text=True,
            ).splitlines()
            return candidate_report(read, build_index(ROOT, paths, key, read_json=read), key)

        # The archived seam outcomes were measured before the east-sheet corrections.
        result = historical_replay(KEY, "136d736093ed33f4e15006836deb2a55983212fa")
        self.assertEqual(result["diagnosis"]["rigid"]["label"], "conflicting evidence")
        self.assertAlmostEqual(result["absolute"]["summary"]["rigid"]["evaluation"]["rmse"]["m"], 1.47433921)
        summary = result["relative"]["summary"]
        self.assertEqual(summary["originating"]["rigid"]["changes_vs_original"],
                         {"improved": 12, "worsened": 7, "unchanged": 0})
        self.assertEqual(summary["all"]["rigid"]["changes_vs_original"]["worsened"], 8)
        self.assertEqual(len(result["relative"]["pairs"]), 7)
        self.assertIsNone(result["rendered_visibility"])
        live = replay(KEY)
        peer = "g02629190102:02629_02_1901-0172:"
        tracker = json.loads((ROOT / "data/placement-tracker.json").read_text())
        entry = next(row for row in tracker["entries"] if row["key"] == peer)
        actual_neighbor = live["relative"]["pairs"][peer]["placements"][peer]
        self.assertEqual(actual_neighbor["anchors"], entry["currentAnchors"])
        self.assertEqual(live["absolute"]["summary"]["rigid"], result["absolute"]["summary"]["rigid"])
        key = "g02629190102:02629_02_1901-0157:"
        contrast = historical_replay(key, "03f152d817c1c0f4f6caf64b8668ccaf50809d86")
        self.assertEqual(contrast["diagnosis"]["rigid"]["label"], "retain original")
        self.assertIn("better_fit_worse_evaluation", contrast["diagnosis"]["rigid"]["findings"])
        self.assertFalse(contrast["relative"]["pairs"])
        current = replay(key)
        self.assertEqual(current["diagnosis"]["rigid"]["label"], "further review required")
        self.assertIn("protected_placement", current["diagnosis"]["rigid"]["findings"])
        self.assertEqual(current["absolute"]["summary"], contrast["absolute"]["summary"])
