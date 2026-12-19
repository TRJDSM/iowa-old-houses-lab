import json
from math import pi
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_alignment_replay import SHEET28, replay_sheet28
from lab_model_comparison import compare_alignment
from lab_transform import Transform, fit_least_squares_translation, fit_rigid, fit_similarity

SOURCE = np.array([[0, 0], [8, 0], [0, 5], [3, 9]])


def dataset(fit, targets, check, check_targets):
    frame = {"id": "local", "kind": "cartesian", "unit": "m", "axes": ["east", "north"]}
    data = {"source_frame": frame.copy(), "target_frame": frame.copy()}
    for role, source, target in (("fit", fit, targets), ("evaluation", check, check_targets)):
        data[role] = [
            {"id": f"{role}-{i}", "source": list(a), "target": list(b)}
            for i, (a, b) in enumerate(zip(source.tolist(), target.tolist(), strict=True))
        ]
    return data


class TransformTests(unittest.TestCase):
    def test_rigid_translation_rotation_and_identity(self):
        target = SOURCE @ np.array([[0, 1], [-1, 0]]) + [5, -2]
        result = fit_rigid(SOURCE, target)
        self.assertAlmostEqual(result.angle, pi / 2)
        self.assertEqual(result.scale, 1)
        np.testing.assert_allclose(result.parameters()["translation"], [5, -2], atol=1e-12)
        np.testing.assert_allclose(result.apply(SOURCE), target, atol=1e-12)
        np.testing.assert_allclose(fit_rigid(SOURCE, SOURCE).apply(SOURCE), SOURCE, atol=1e-12)
        np.testing.assert_allclose(fit_similarity(SOURCE, SOURCE).apply(SOURCE), SOURCE, atol=1e-12)
        self.assertEqual(fit_least_squares_translation(
            SOURCE, SOURCE + [5, -2]).parameters()["translation"], [5, -2])

    def test_similarity_inverse_and_composition(self):
        target = SOURCE @ np.array([[0, -2], [2, 0]]) + [4, 7]
        fitted = fit_similarity(SOURCE, target)
        self.assertAlmostEqual(fitted.scale, 2)
        self.assertAlmostEqual(fitted.angle, -pi / 2)
        np.testing.assert_allclose(fitted.apply(SOURCE), target, atol=1e-12)
        np.testing.assert_allclose(fitted.inverse().apply(target), SOURCE, atol=1e-12)
        other = Transform(0.7, 0.25, (2, 1), (10, 4))
        np.testing.assert_allclose(fitted.then(other).apply(SOURCE), other.apply(target), atol=1e-12)

    def test_large_common_origin(self):
        source = SOURCE + [2**40, -(2**40)]
        target = 2 * (SOURCE @ np.array([[0, 1], [-1, 0]])) + [2**40, -(2**40)]
        fitted = fit_similarity(source, target)
        self.assertAlmostEqual(fitted.scale, 2)
        self.assertAlmostEqual(fitted.angle, pi / 2)
        np.testing.assert_array_equal(fitted.apply(source), target)

    def test_rejects_reflection_and_degenerate_support(self):
        for fit in (fit_rigid, fit_similarity):
            with self.subTest(model=fit.__name__):
                with self.assertRaisesRegex(ValueError, "reflection"):
                    fit(SOURCE, SOURCE * [-1, 1])
                with self.assertRaisesRegex(ValueError, "coincident"):
                    fit(SOURCE, np.zeros_like(SOURCE))
                with self.assertRaisesRegex(ValueError, "two-dimensional support"):
                    fit(SOURCE, SOURCE * [1, 0])
                with self.assertRaisesRegex(ValueError, "three|3 matched"):
                    fit(SOURCE[:2], SOURCE[:2])
        with self.assertRaises(ValueError):
            Transform(scale=-1)

    def test_coordinate_direction(self):
        source = SOURCE + [20, 20]
        target = SOURCE @ np.array([[0, 1], [-1, 0]]) + [20, 20]
        check = source[:1] + [1, 1]
        data = dataset(source, target, check, check)
        cartesian = compare_alignment(data)
        self.assertAlmostEqual(cartesian["models"]["rigid"]["parameters"]["rotation_degrees_clockwise"], -90)
        raster = {"id": "test", "kind": "raster", "unit": "px", "axes": ["right", "down"],
                  "size": [50, 50], "convention": "outer-edge"}
        data.update(source_frame=raster.copy(), target_frame=raster.copy())
        result = compare_alignment(data)
        self.assertAlmostEqual(result["models"]["rigid"]["parameters"]["rotation_degrees_clockwise"], 90)

    def test_selection_and_evaluation_do_not_change_fit_and_report_tradeoff(self):
        check = np.array([[20, 20], [22, 30]])
        data = dataset(SOURCE, 2 * SOURCE, check, check)
        data["selection"] = [{"id": "selection-0", "source": [50, 100], "target": [0, 0]}]
        result = compare_alignment(data)
        self.assertEqual(result["support"]["selection"]["count"], 1)
        rigid = result["models"]["rigid"]
        similarity = result["models"]["similarity"]
        self.assertLess(similarity["fit"]["after"]["rmse"], rigid["fit"]["after"]["rmse"])
        self.assertGreater(similarity["evaluation"]["after"]["rmse"], rigid["evaluation"]["after"]["rmse"])
        diagnostic, = [row for row in result["evaluation_tradeoffs"]
                       if (row["simpler"], row["more_flexible"]) == ("rigid", "similarity")]
        self.assertEqual(diagnostic["worst_evaluation_regression"]["id"], "evaluation-1")
        data["selection"][0]["target"] = [100, 200]
        data["evaluation"][0]["target"] = [40, 40]
        rescored = compare_alignment(data)
        for name, model in result["models"].items():
            self.assertEqual(model["parameters"], rescored["models"][name]["parameters"])
        data["selection"][0]["id"] = "fit-0"
        with self.assertRaisesRegex(ValueError, "unique across all splits"):
            compare_alignment(data)

    def test_sheet28_replay_discrepancies_and_archive_independence(self):
        record = json.loads((ROOT / SHEET28).read_text())
        result = replay_sheet28(record)
        self.assertIn("exploratory", result["evaluation_status"])
        self.assertEqual(result["support"]["fit"]["count"], 4)
        self.assertEqual(result["support"]["evaluation"]["count"], 5)
        self.assertEqual(result["support"]["evaluation"]["outside_fit_bounds"], 3)
        self.assertAlmostEqual(
            result["archive_comparison"]["rigid"]["rotation_degrees_clockwise"]["calculated"],
            0.60251523933,
        )
        self.assertAlmostEqual(result["archive_comparison"]["rmse"]["baseline"]["fit"]["difference"],
                               -0.00578423918)
        for model in record["models"]:
            model["fitRMSE"] = model["checkRMSE"] = 999
        record["rotationDegreesClockwiseImage"] = -999
        record["translationPx"] = [999, 999]
        self.assertEqual(replay_sheet28(record)["models"], result["models"])

    def test_pipeline_cli_both_formats(self):
        command = [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"), "align", "--sheet28"]
        as_text = subprocess.check_output(command, text=True)
        self.assertIn("similarity vs rigid", as_text)
        as_json = json.loads(subprocess.check_output([*command, "--json"], text=True))
        self.assertTrue(as_json["ok"])
        self.assertIn("before_residual", as_json["models"]["rigid"]["evaluation"]["measurements"][0])

    def test_pipeline_generic_dataset_and_degeneracy(self):
        check = np.array([[15, 20]])
        data = dataset(SOURCE, SOURCE + [4, 2], check, check + [4, 2])
        with TemporaryDirectory() as directory:
            path = Path(directory) / "controls.json"
            command = [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"),
                       "align", "--input", str(path), "--json"]
            path.write_text(json.dumps(data))
            result = json.loads(subprocess.check_output(command, text=True))
            self.assertEqual(result["models"]["translation_least_squares"]["parameters"]["translation"], [4, 2])
            data["fit"] = data["fit"][:2]
            path.write_text(json.dumps(data))
            failed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(failed.returncode, 1)
            self.assertIn("3 matched fitting pairs", json.loads(failed.stdout)["error"])
