import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from lab_evidence import EvidenceIndex


class EvidenceTests(unittest.TestCase):
    def inspect(self, source, part):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "pipeline.py"), "evidence", source, part, "--json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def test_approved_sheet_combines_generations_without_modification(self):
        protected = ("review.html", "data/baseline-1901.json",
                     "data/placement-tracker.json", "data/approved-anchors.json")
        before = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                  for path in protected}
        report = self.inspect("g02629190101:02629_01_1901-0073", "")
        self.assertEqual(report["current"]["status"], "approved")
        controls = [p for row in report["evidence"] if row["category"] == "geographic_control"
                    for p in row["provenance"]]
        self.assertTrue(any(p["generation"] == "first_run" and p["phase3_recognized"] for p in controls))
        self.assertTrue(any(p["path"] == "experiments/s73-20261218/reserved.json"
                            and p["role"] == "formerly reserved" and p["validation"] == "exploratory"
                            for p in controls))
        self.assertEqual(before, {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                                  for path in protected})

    def test_volume_two_index_leads_preserve_disjoint_parts(self):
        report = self.inspect("g02629190102:02629_02_1901-0232", "a")
        leads = [r for r in report["evidence"] if r["category"] == "street_index_lead"]
        self.assertTrue(leads)
        for row in leads:
            self.assertEqual(row["match"], "candidate_only")
            self.assertEqual(row["keys"], [])
            self.assertEqual({k.rsplit(":", 1)[1] for k in row["unresolved"][0]["candidates"]},
                             set("abcdefg"))

    def test_exact_repeat_preserves_both_roles_and_counts_one_record(self):
        key = "g02629190101:02629_01_1901-0073:"
        index = EvidenceIndex({"entries": [{"part": None, "sheet": 73, "key": key}]}, {})
        refs = [index.resolve(key)]
        for path, role, generation, phase3 in (
            ("one.json", "fit", "first_run", True),
            ("two.json", "check", "later", False),
        ):
            index.add(path, "/0", "geographic_control", refs, {"uv": [.1, .2]},
                      generation=generation, role=role, phase3=phase3, frame="same crop")
        record, = index.records.values()
        self.assertEqual([p["role"] for p in record["provenance"]], ["fit", "check"])
        self.assertEqual(index.summary()["duplicate_record_provenances"], 1)
        self.assertEqual(index.summary()["coverage"]["geographic_control"]["records"], 1)
