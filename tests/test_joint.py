"""Synthetic translations and preserved eastern replay. Never edit source data."""

from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_evidence import build_index
from lab_joint import distinct_states, joint_report
from lab_joint_fit import experiment
from lab_seams import Endpoint, Seam, group_observations

FIXTURE = ROOT / "docs/runs/20261220T0245Z-east-5f/synthetic.json"
DIGEST = "59d0da43b7c8d6f7e3d1d9e3968c62d9bb98db5db61c5e5668d916d8f79e2fdf"
KEYS = [f"g02629190102:02629_02_1901-0{number}:" for number in (162, 163, 172)]


def cli(*args):
    return json.loads(subprocess.check_output(
        [sys.executable, "-B", "scripts/pipeline.py", *args, "--json"], cwd=ROOT))


def frozen(doc):
    raw = json.dumps(doc, sort_keys=True).encode()
    return experiment(raw, sha256(raw).hexdigest(), {})


class TranslationTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(FIXTURE.read_bytes())
        self.rows = self.doc["observations"]
        self.a, self.b, self.c = self.doc["placements"]

    def test_known_translations_approved_fixed_and_viewer_rescore(self):
        result = cli("joint-fit", "--input", str(FIXTURE), "--sha256", DIGEST)
        self.assertEqual(result["fixed"], [self.c])
        solution = result["solution"]
        self.assertEqual(solution["rank"], 4)
        for k, expected in ((self.a, [3, -2]), (self.b, [-4, 6])):
            self.assertLess(math.dist(solution["shifts_en_m"][k], expected), 1e-7)
            self.assertLess(result["encoding_max_m"][k], 1e-6)
        self.assertEqual(result["proposal"][self.c][1], self.doc["placements"][self.c]["anchors"])
        for row in result["measurements"].values():
            self.assertLess(row["after"]["distance"]["m"], 1e-6)
        self.assertEqual(len(result["sensitivity"]), 18)
        self.assertTrue(result["huber_check"]["converged"])

    def test_correspondence_error_in_check_never_moves_fit(self):
        before = frozen(self.doc)
        self.rows[-1]["target_m"][0] -= 50
        self.rows[-1]["exposed"] = True
        self.rows[-2]["target_m"][1] += 20
        result = frozen(self.doc)
        self.assertEqual(before["proposal_sha256"], result["proposal_sha256"])
        self.assertIn("synthetic-5", result["absolute_regressions"])
        self.assertIn("evaluation/exploratory/absolute", result["summary"])

    def test_wrong_tie_conflicts_with_geography_and_deletion_reveals_it(self):
        self.doc["max_shift_m"] = 40
        self.rows[2]["peer_uv"][0] += 0.09
        result = frozen(self.doc)
        self.assertGreater(result["summary"]["fit/absolute"]["after"]["point"]["rmse"]["m"], 1)
        self.assertTrue(result["absolute_regressions"])
        trial = next(t for t in result["sensitivity"] if t.get("value") == "synthetic-3")
        self.assertGreater(trial["change_m"][self.b], 1)
        self.assertTrue(any(t["deferred"] for t in result["sensitivity"]))

    def test_pure_differences_common_drift_and_no_fit(self):
        self.rows[:] = [self.rows[2]]
        s = frozen(self.doc)["solution"]
        self.assertEqual(s["rank"], 2)
        self.assertEqual(s["components"][0]["common_drift_dof"], 2)
        self.assertIsNone(s["shifts_en_m"])
        self.rows[0]["role"] = "selection"
        s = frozen(self.doc)["solution"]
        self.assertEqual(s["rank"], 0)
        self.assertEqual(len(s["null_directions"]), 4)

    def test_disconnected_even_when_approved_tie_fixes_algebra(self):
        del self.rows[2]
        s = frozen(self.doc)["solution"]
        self.assertEqual(len(s["components"]), 2)
        self.assertEqual(s["rank"], 4)
        self.assertIsNone(s["shifts_en_m"])
        self.assertIn("Insufficient absolute", s["deferred"][0])
        del self.rows[2]
        s = frozen(self.doc)["solution"]
        self.assertEqual(s["rank"], 2)
        self.assertEqual(s["components"][1]["common_drift_dof"], 2)

    def test_one_block_and_shared_reference(self):
        self.rows[1]["block"] = self.rows[0]["block"]
        s = frozen(self.doc)["solution"]
        self.assertEqual(s["rank"], 4)
        self.assertIsNone(s["shifts_en_m"])
        self.assertAlmostEqual(s["weights"]["synthetic-0"], 0.5)
        self.rows[1]["block"] = "different"
        self.rows[1]["family"] = self.rows[0]["family"]
        result = frozen(self.doc)
        self.assertAlmostEqual(result["solution"]["weights"]["synthetic-1"], 0.5)
        self.assertTrue(next(t for t in result["sensitivity"]
                             if t.get("remove") == "family" and t["value"] == "synthetic-0")["deferred"])

    def test_line_restricts_one_direction_only(self):
        self.rows[2]["line_uv"] = [1, 1]
        del self.rows[3]
        s = frozen(self.doc)["solution"]
        self.assertEqual(s["rank"], 3)
        self.assertEqual(s["components"][0]["common_drift_dof"], 0)
        self.assertEqual(len(s["null_directions"]), 1)
        self.assertIsNone(s["shifts_en_m"])
        self.rows.insert(3, json.loads(FIXTURE.read_bytes())["observations"][3])
        self.rows[3]["line_uv"] = [0, 1]
        result = frozen(self.doc)
        self.assertEqual(result["solution"]["rank"], 4)
        self.assertLess(math.dist(result["solution"]["shifts_en_m"][self.b], [-4, 6]), 1e-6)
        self.assertEqual(result["summary"]["fit/relative"]["after"]["normal_only"]["count"], 2)

    def test_weak_and_over_bound(self):
        self.rows[2]["sigma_m"] = self.rows[3]["sigma_m"] = 1e6
        self.assertIn("Weak", frozen(self.doc)["solution"]["deferred"][0])
        self.rows[2]["sigma_m"] = self.rows[3]["sigma_m"] = 1
        self.doc["max_shift_m"] = 5
        self.assertIn("bound", frozen(self.doc)["solution"]["deferred"][0])

    def test_duplicate_and_exact_reciprocal_no_influence(self):
        original = frozen(self.doc)["solution"]
        row = self.rows[2]
        self.rows += [dict(row, id="copy"), dict(row, id="reverse", key=self.b, peer=self.a)]
        result = frozen(self.doc)
        self.assertEqual(result["solution"], original)
        self.assertEqual(len(result["duplicates"]), 2)
        self.rows[-1]["peer_uv"] = [0.1, 0.9]
        with self.assertRaisesRegex(ValueError, "contrast"):
            frozen(self.doc)

    def test_manifest_role_and_weight_guards(self):
        with self.assertRaisesRegex(ValueError, "changed"):
            experiment(FIXTURE.read_bytes() + b" ", DIGEST, {})
        for changes in ({"uncertainty": ""}, {"independent": False}, {"sigma_m": 0},
                        {"feature": "synthetic-4"}, {"block": "synthetic-5"},
                        {"street": "synthetic-5"}, {"parcel": "synthetic-5"}):
            doc = deepcopy(self.doc)
            doc["observations"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                frozen(doc)
        with self.assertRaisesRegex(ValueError, "fictional"):
            experiment(FIXTURE.read_bytes(), DIGEST, {self.a: {}})

    def test_cannot_override_a_current_approval(self):
        self.doc["synthetic"] = False
        current = deepcopy(self.doc["placements"])
        for place in self.doc["placements"].values():
            place["source_sha256"] = DIGEST
        self.doc["placements"][self.c]["approved"] = False
        raw = json.dumps(self.doc).encode()
        with self.assertRaisesRegex(ValueError, "approvals"):
            experiment(raw, sha256(raw).hexdigest(), current)

    def test_disconnected_supported_components(self):
        del self.rows[2:4]
        for i, uv in enumerate(([0, 0], [1, 0])):
            label = f"independent-{i}"
            row = dict(self.rows[i], key=self.b, uv=uv, id=label, feature=label, block=label,
                       street=label, parcel=label, family=label)
            self.rows.append(row)
        result = frozen(self.doc)
        self.assertEqual(len(result["solution"]["components"]), 2)
        self.assertLess(math.dist(result["solution"]["shifts_en_m"][self.b], [-4, 6]), 1e-6)

    def test_conflicting_absolute_control_weight(self):
        self.rows[1]["target_m"][0] += 10
        result = frozen(self.doc)
        self.assertAlmostEqual(result["solution"]["shifts_en_m"][self.a][0], 7, places=6)
        self.assertLess(result["huber_check"]["last_factors"]["synthetic-1"], 1)
        self.rows[1]["sigma_m"] = 2
        result = frozen(self.doc)
        self.assertAlmostEqual(result["solution"]["shifts_en_m"][self.a][0], 3 + 10/7, places=6)


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        checkpoint = "136d736093ed33f4e15006836deb2a55983212fa"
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
        cls.report = joint_report(read, build_index(ROOT, paths, read_json=read), KEYS)
        cls.rows = cls.report["combinations"]

    def test_live_replay_starts_from_current_tracker_geometry(self):
        live = cli("joint", *KEYS)
        tracker = json.loads((ROOT / "data/placement-tracker.json").read_text())
        entries = {row["key"]: row for row in tracker["entries"]}
        for key, place in live["placements"].items():
            state = live["combinations"][0]["states"][key]
            self.assertEqual(place["placement"]["tracker_status"], entries[key]["status"])
            self.assertEqual(place["states"][state]["anchors"], entries[key]["currentAnchors"])
            self.assertEqual(place["states"]["original"]["anchors"], entries[key]["originalAnchors"])
        ids = [row["id"] for row in live["combinations"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_distinct_and_protected_choices(self):
        self.assertEqual(len(self.rows), 36)
        self.assertEqual(len({tuple(r["states"].values()) for r in self.rows}), 36)
        for place in self.report["placements"].values():
            self.assertEqual(place["placement"]["tracker_status"], "deferred")
            self.assertEqual(place["states"]["original"]["anchors"], place["placement"]["anchors"])
            locked = deepcopy(place)
            locked["placement"]["approved_lock"] = True
            self.assertEqual(list(distinct_states(locked)), ["original"])
        self.assertEqual(len(self.report["fixed_external"]), 7)
        self.assertEqual(len(self.report["unsupported_contacts"]), 3)

    def test_simultaneous_and_outward_regressions(self):
        self.assertEqual([len(self.report["supported"][s]) for s in ("internal", "outward")], [8, 26])
        base, single, both = [self.rows[i] for i in (0, 3, 35)]
        vine, = [i for i, v in self.report["definitions"].items() if v["id"] == "Vine hydrant west of SE 7th"]
        self.assertEqual([round(r["seams"][vine]["distance"]["m"], 2) for r in (base, single, both)],
                         [2.31, 11.2, 5.92])
        self.assertEqual(both["internal"]["point"]["count"], 4)
        self.assertEqual(both["internal"]["normal_only"]["count"], 4)
        self.assertAlmostEqual(both["objectives_m"]["internal/normal_only"], 4.164, places=3)
        self.assertEqual(len(both["absolute_regressions"]), 2)
        self.assertEqual(len(both["seam_regressions"]), 4)
        self.assertLess(both["delta_m"]["outward/point"], 0)
        for i in self.report["supported"]["outward"]:
            self.assertEqual(self.rows[27]["seams"][i], both["seams"][i])
        worst = both["outward"]["point"]["worst_regression_vs_original"]
        self.assertAlmostEqual(worst["increase"]["m"], 3.305594, places=6)

    def test_pareto_and_unchanged(self):
        self.assertEqual(len(self.report["pareto"]), 12)
        self.assertIn(0, self.report["pareto"])
        self.assertTrue(all(row["delta_m"]["internal/point"] > 0 for row in self.rows[1:]))
        self.assertEqual(sum(r["multiple_gains"] for r in self.rows), 33)
        for row in self.rows:
            for i in row["dominated_by"]:
                delta = [v - self.rows[i]["objectives_m"][k] for k, v in row["objectives_m"].items()]
                self.assertGreater(max(delta), 0)
                self.assertGreaterEqual(min(delta), 0)

    def test_reciprocal_identity_preserves_line_definition(self):
        a, b = [Endpoint(k, "full", (0.3, 0.5)) for k in KEYS[:2]]
        ties = [Seam(a, b), Seam(b, a), Seam(a, b, (1, 0.5)), Seam(b, a, (1, 0.5))]
        group, = group_observations([(s, {}) for s in ties]).values()
        self.assertEqual(len({tie.identity for tie, _ in group}), 3)
        self.assertEqual(group[1][1]["relationship"], "reciprocal_exact")
