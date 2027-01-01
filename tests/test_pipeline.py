import importlib.util
import io
import json
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/pipeline.py"
SPEC = importlib.util.spec_from_file_location("pipeline", SCRIPT)
pipeline = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pipeline)
SOURCE_47 = "g02629190101:02629_01_1901-0047"


class PipelineTests(unittest.TestCase):
    def invoke(self, *args):
        with patch("sys.argv", [str(SCRIPT), *args, "--json"]), redirect_stdout(io.StringIO()) as out:
            code = pipeline.main()
        return code, json.loads(out.getvalue())

    def test_audit_fails_if_viewer_prints_before_failing(self):
        partial = subprocess.CalledProcessError(
            1, "node", output="partial counts", stderr="AssertionError: viewer drift",
        )
        with patch.object(pipeline, "run", side_effect=['{"ready": true}', '{}', partial]):
            code, result = self.invoke("audit")
        self.assertEqual(code, 1)
        self.assertFalse(result["ok"])
        self.assertTrue(result["checks"]["cache"]["ok"])
        self.assertFalse(result["checks"]["viewer"]["ok"])
        self.assertEqual(result["checks"]["viewer"]["error"], ["AssertionError: viewer drift"])

    def test_status_counts_unchanged_review(self):
        with patch.object(pipeline, "run", return_value="{}"):
            code, result = self.invoke("status")
        self.assertEqual(code, 0)
        self.assertEqual(result["placements"], sum(result["status_counts"].values()))
        self.assertLess(result["distinct_scans"], result["placements"])
        self.assertEqual(
            result["pending_review"],
            result["status_counts"]["candidate_pending_review"] + len(result["unchanged_pending_review"]),
        )

    def test_inspection_distinguishes_tracker_from_history(self):
        code, result = self.invoke("inspect", SOURCE_47, "")
        self.assertEqual(code, 0)
        # 47 returns to review when its display changes, so compare with the live tracker and the lock.
        root = Path(pipeline.__file__).resolve().parents[1]
        entry, = (e for e in json.loads((root / "data/placement-tracker.json").read_text())["entries"]
                  if e["key"] == SOURCE_47 + ":")
        approval = [a for a in json.loads((root / "data/approved-anchors.json").read_text())["approvals"]
                    if a["key"] == SOURCE_47 + ":"]
        self.assertEqual(result["current"]["status"], entry["status"])
        self.assertEqual(result["pending_review"], not approval)
        if approval:
            self.assertEqual(result["repository_approval"]["approvalRecord"], approval[0]["approvalRecord"])
        else:
            self.assertFalse(result["repository_approval"])
        self.assertEqual(result["historical_first_run"]["historical_status"], "deferred")

    def test_inspection_requires_exact_part(self):
        code, result = self.invoke("inspect", SOURCE_47, "a")
        self.assertEqual(code, 1)
        self.assertFalse(result["ok"])
