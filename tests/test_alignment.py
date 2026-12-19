import copy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_alignment import analyze_translation, displacement, median_translation
from lab_alignment_replay import SHEET27, replay_sheet27


def dataset(fit_offsets, evaluation_offsets):
    frame = {"id": "synthetic", "kind": "cartesian", "axes": ["east", "north"], "unit": "m"}
    data = {"source_frame": frame.copy(), "target_frame": frame.copy()}
    for role, offsets in (("fit", fit_offsets), ("evaluation", evaluation_offsets)):
        data[role] = []
        for i, (dx, dy) in enumerate(offsets):
            x = i * 10 + (100 if role == "evaluation" else 0)
            data[role].append({"id": f"{role}-{i}", "source": [x, 3], "target": [x + dx, 3 + dy]})
    return data


class AlignmentTests(unittest.TestCase):
    def test_known_translation_preserves_baseline_and_input(self):
        data = dataset([(3, -4)] * 2, [(3, -4)])
        original = copy.deepcopy(data)
        result = analyze_translation(data)
        self.assertEqual(data, original)
        self.assertEqual(displacement([1, 2], [4, -2]), (3, -4))
        self.assertEqual(result["translation"], (3, -4))
        self.assertEqual(result["baseline_translation"], (0, 0))
        for role in ("fit", "evaluation"):
            group = result[role]
            self.assertEqual(group["before"], {"rmse": 5, "median_error": 5, "maximum_error": 5})
            self.assertEqual(group["after"], {"rmse": 0, "median_error": 0, "maximum_error": 0})
            self.assertEqual(group["measurements"][0]["before_residual"], (3, -4))
            self.assertEqual(group["measurements"][0]["after_residual"], (0, 0))

    def test_zero_displacement(self):
        result = analyze_translation(dataset([(0, 0)], [(0, 0)]))
        self.assertEqual(result["translation"], (0, 0))
        self.assertIsNone(result["evaluation"]["worst_regression"])

    def test_outlier_and_even_component_medians(self):
        fit = [(2, -3), (2, -3), (100, 50)]
        result = analyze_translation(dataset(fit, [(2, -3)]))
        self.assertEqual(result["translation"], (2, -3))
        self.assertAlmostEqual(result["fit"]["after"]["maximum_error"], (98**2 + 53**2) ** 0.5)
        self.assertEqual(median_translation([((0, 0), (1, -4)), ((1, 1), (3, 0))]), (1.5, -2.5))
        with self.assertRaises(ValueError):
            median_translation([])

    def test_worsening_evaluation_cannot_influence_fit(self):
        result = analyze_translation(dataset([(3, 4)], [(0, 0), (0, 2)]))
        self.assertEqual(result["translation"], (3, 4))
        evaluation = result["evaluation"]
        self.assertGreater(evaluation["after"]["rmse"], evaluation["before"]["rmse"])
        self.assertEqual(evaluation["measurements"][0]["after_residual"], (-3, -4))
        self.assertEqual(evaluation["worst_regression"], {"id": "evaluation-0", "increase": 5})

    def test_invalid_inputs(self):
        for key, value in (("unit", "ft"), ("unit", "degrees"),
                           ("axes", ["east", "south"]), ("id", "other")):
            with self.subTest(key=key, value=value):
                data = dataset([(1, 2)], [(3, 4)])
                data["target_frame"][key] = value
                with self.assertRaises(ValueError):
                    analyze_translation(data)
        for invalid in ([True, 0], ["1", 2], [float("nan"), 0], [float("inf"), 0], [1]):
            with self.subTest(point=invalid):
                data = dataset([(1, 2)], [(3, 4)])
                data["fit"][0]["source"] = invalid
                with self.assertRaises(ValueError):
                    analyze_translation(data)
        for split in ("fit", "evaluation"):
            data = dataset([(1, 2)], [(3, 4)])
            data[split] = []
            with self.assertRaises(ValueError):
                analyze_translation(data)
        data = dataset([(1, 2)], [(3, 4)])
        data["evaluation"][0].update(data["fit"][0], id="new-id")
        with self.assertRaisesRegex(ValueError, "duplicate coordinate pair"):
            analyze_translation(data)

    def test_pixel_conventions_and_bounds(self):
        frame = {"id": "raster A", "kind": "raster", "axes": ["right", "down"], "unit": "px",
                 "size": [200, 100], "convention": "center-index"}
        data = dataset([(1, 2)], [(3, 4)])
        data.update(source_frame=frame.copy(), target_frame=frame.copy())
        data["fit"][0]["source"] = [-0.25, 3]
        self.assertEqual(analyze_translation(data)["translation"], (1.25, 2))
        data["target_frame"]["convention"] = "outer-edge"
        with self.assertRaisesRegex(ValueError, "identical coordinate frames"):
            analyze_translation(data)
        data["source_frame"]["convention"] = "outer-edge"
        with self.assertRaisesRegex(ValueError, "outside declared raster"):
            analyze_translation(data)

    def test_sheet27_replay_and_archive_independence(self):
        record = json.loads((ROOT / SHEET27).read_text())
        result = replay_sheet27(record)
        self.assertTrue(result["ok"])
        self.assertIn("exploratory", result["evaluation_status"])
        self.assertEqual(result["translation"], (-22, 2))
        self.assertEqual(result["evaluation"]["count"], 6)
        self.assertEqual(len(result["shared_groups"]), 2)
        self.assertIsNone(result["evaluation"]["worst_regression"])
        self.assertAlmostEqual(result["evaluation"]["after"]["rmse"], 3.9370039370059056)
        record.update(shiftPx=[100, 100], fitRMSEPx=[0, 0], checkRMSEPx=[0, 0])
        mismatching = replay_sheet27(record)
        self.assertFalse(mismatching["ok"])
        for key in ("translation", "fit", "evaluation"):
            self.assertEqual(result[key], mismatching[key])

    def test_pipeline_replay_json(self):
        completed = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"), "translate", "--sheet27", "--json"],
            capture_output=True, text=True, check=True,
        )
        result = json.loads(completed.stdout)
        self.assertTrue(result["ok"])
        self.assertEqual(result["input"], SHEET27)

    def test_pipeline_generic_input_and_error(self):
        data = dataset([(3, -4)], [(3, -4)])
        with TemporaryDirectory() as temp:
            path = Path(temp) / "pairs.json"
            command = [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"),
                       "translate", "--input", str(path), "--json"]
            path.write_text(json.dumps(data))
            completed = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(completed.stdout)["translation"], [3, -4])
            data["evaluation"] = []
            path.write_text(json.dumps(data))
            rejected = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(rejected.returncode, 1)
            self.assertIn("evaluation", json.loads(rejected.stdout)["error"])
