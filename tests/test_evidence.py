import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from lab_evidence import EvidenceIndex, index_network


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
        # 73 returns to review when its display changes, so compare with the live tracker.
        entry, = (e for e in json.loads((ROOT / "data/placement-tracker.json").read_text())["entries"]
                  if e["key"] == "g02629190101:02629_01_1901-0073:")
        self.assertEqual(report["current"]["status"], entry["status"])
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

    def test_historical_network_reconciles_pairs_without_expanding_components(self):
        entries = [{"key": f"source:{n}:{part or ''}", "sheet": n, "part": part}
                   for n, part in ((49, None), (66, None), (67, None), (65, "a"), (65, "c"))]
        index = EvidenceIndex({"entries": entries}, {})
        index.add("report.json", "/seams/0", "relative_seam",
                  [index.resolve(49), index.resolve(66)], {}, generation="first_run")
        index_network(index, {
            "reported_ties": {"49": ["66", "65", "67"], "66": ["49"]},
            "static_components": [["49", "66", "67"]],
            "clusters": {"[49, 66]": {"outer": ["67"], "static_reported_links": []}},
            "0": {"summary": {"pairs": 3}, "approved_components": []},
            "10": {"summary": {"pairs": 4}, "approved_components": []},
        })
        network = index.summary()["historical_network"]
        self.assertEqual(network["reported_pair_count"], 3)
        self.assertEqual(network["repeated_directional_entries"], 1)
        self.assertEqual(network["pairs_also_indexed_as_relative_seams"], 1)
        self.assertEqual(network["network_only_pairs"], [("source:49:", "source:67:")])
        self.assertEqual(network["unresolved_reported_pairs"][0][1]["candidates"],
                         ["source:65:a", "source:65:c"])
        self.assertEqual(sum(row["category"] == "relative_seam" for row in index.records.values()), 1)

    def test_collection_distinguishes_imagery_years_and_unlocated_assessor_leads(self):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "pipeline.py"), "evidence", "--json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        summary = report["summary"]
        self.assertEqual(summary["unresolved_reference_occurrences"].get("unmatched", 0), 0)
        self.assertEqual(summary["coverage"]["reference_imagery"]["records"], 5)
        self.assertEqual(summary["records_without_placement_references"]["assessor_lead"], 387)
        self.assertEqual(summary["coverage"]["assessor_lead"]["exact_placements"], 1)
        self.assertEqual(summary["historical_network"]["pairs_also_indexed_as_relative_seams"], 28)
        self.assertEqual(report["files"]["experiments/s73-20261218/plats.json"]["disposition"], "duplicate")
        self.assertEqual(report["files"]["experiments/s73-20261218/county.json"]["disposition"],
                         "reference_only")
