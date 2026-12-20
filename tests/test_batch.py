"""Coverage for collection selection, conservative queues and interrupted batches."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from lab_batch import checkpoint, diagnostic, pair_inputs, priority, selection_for, unit


class BatchTests(unittest.TestCase):
    def test_exact_selection(self):
        entries = {f"source:{i}:" for i in range(260)}
        entries = dict.fromkeys(entries)
        self.assertEqual(len(selection_for(entries, None)), 260)
        self.assertEqual(selection_for(entries, ["source:1:"]), ["source:1:"])
        for keys in (["source:1"], ["source:1:", "source:1:"]):
            with self.assertRaises(ValueError):
                selection_for(entries, keys)

    def test_contact_and_recorded_pairs_with_subset(self):
        faces = {"a": box(0, 0, 1, 1), "b": box(1, 0, 2, 1),
                 "c": box(10, 0, 12, 1), "d": box(11, 0, 13, 1)}
        recorded = {"keys": ["a", "c"], "category": "relative_seam", "unresolved": []}
        unresolved = {"keys": ["a", "d"], "category": "relative_seam", "unresolved": [{"key": None}]}
        pairs = pair_inputs([recorded, unresolved], faces, {"a"})
        self.assertEqual(dict(pairs), {("a", "b"): [], ("a", "c"): [recorded]})

    def test_queue_distinguishes_contacts_from_measured_discrepancies(self):
        row = {"protected": False, "pending_review": False, "clipping": {},
               "feature_clipping": {"status": "missing_evidence"},
               "historical_grid": {"status": "missing_evidence"},
               "geography": {"status": "missing_evidence"},
               "evidence": {"exact": {"street_index_lead": 100}}}
        contact = {"status": "geometric_contact_only"}
        self.assertEqual(priority(row, [contact]), ["Insufficient evidence for further automated conclusions"])
        row["geography"] = {"status": "historical_exploratory",
                            "summary": {"current": {"evaluation": {"count": 3}}}}
        expected = ["Retained-original or correction investigations", "New historical controls required"]
        self.assertEqual(priority(row, [contact]), expected)
        seam = {"status": "historical_exploratory", "archived_regressions": [{"model": "rigid"}]}
        self.assertEqual(priority(row, [seam]), ["Neighbor conflicts for joint investigation", *expected])
        self.assertEqual(priority(dict(row, protected=True), []), ["Protected placements"])
        self.assertEqual(priority(dict(row, pending_review=True), []), ["Human review requirements"])

    def test_checkpoint_interrupt_resume_and_failed_diagnostics(self):
        manifest = {"schema": 1, "keys": ["test:"], "inputs": {"files": {"a": "first"}}}
        success = Mock(return_value={"status": "supported_static_measurement"})
        interrupted = Mock(side_effect=KeyboardInterrupt)
        failure = Mock(side_effect=ValueError("broken evidence"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "batch"
            with self.assertRaises(KeyboardInterrupt), checkpoint(path, manifest, False):
                self.assertFalse(unit(path, "first", success)[1])
                unit(path, "failed", lambda: diagnostic(failure))
                unit(path, "second", interrupted)
            self.assertFalse((path / "second.json").exists())
            changed = deepcopy(manifest)
            changed["inputs"]["files"]["a"] = "changed"
            with self.assertRaisesRegex(ValueError, "inputs"):
                with checkpoint(path, changed, True):
                    self.fail("Changed inputs were accepted")
            with checkpoint(path, manifest, True):
                self.assertTrue(unit(path, "first", success)[1])
                failed, reused = unit(path, "failed", lambda: diagnostic(failure))
                self.assertTrue(reused)
                self.assertEqual(failed["status"], "execution_failure")
                self.assertIn("broken evidence", failed["error"])
                self.assertFalse(unit(path, "second", success)[1])
            self.assertEqual(success.call_count, 2)
            failure.assert_called_once()
            saved = json.loads((path / "first.json").read_text())
            saved["result"]["status"] = "tampered"
            (path / "first.json").write_text(json.dumps(saved))
            with checkpoint(path, manifest, True), self.assertRaisesRegex(ValueError, "Invalid checkpoint"):
                unit(path, "first", success)
