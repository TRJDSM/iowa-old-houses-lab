import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE_47 = "g02629190101:02629_01_1901-0047"
SOURCE_162 = "g02629190102:02629_02_1901-0162"


class ScreenTests(unittest.TestCase):
    def test_subset_matches_individual_reports_and_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            archives = Path(directory) / "empty-archives"
            archives.mkdir()

            def invoke(*args):
                return subprocess.run(
                    [sys.executable, "-B", str(ROOT / "scripts/pipeline.py"), *args, "--json"],
                    cwd=directory, env={**os.environ, "OIH_ARCHIVE_DIR": str(archives)},
                    capture_output=True, text=True,
                )

            command = ("screen", "--output", str(output),
                       "--key", SOURCE_47 + ":", "--key", SOURCE_162 + ":")
            proc = invoke(*command)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            original = output.read_bytes()
            report = json.loads(original)
            self.assertEqual(report["scope"], "subset")
            self.assertEqual(report["summary"]["processed"], 2)
            self.assertEqual(report["summary"]["missing_evidence"]["original_dimensions"], 2)
            self.assertEqual(report["summary"]["unknown_building_coverage"], 2)
            self.assertIn("data/controls/65-47-display.json", report["input_sha256"])
            for row, source in zip(report["placements"], (SOURCE_47, SOURCE_162), strict=True):
                single = invoke("clip", source, "")
                self.assertEqual(single.returncode, 0, single.stdout + single.stderr)
                diagnostic = json.loads(single.stdout)
                self.assertEqual({field: row[field] for field in diagnostic}, diagnostic)
            self.assertEqual(invoke(*command).returncode, 1)
            self.assertEqual(output.read_bytes(), original)
            unexpected = Path(directory) / "unexpected.json"
            failed = invoke("screen", "--output", str(unexpected), "--key", SOURCE_47 + ":a")
            self.assertEqual(failed.returncode, 1)
            self.assertFalse(unexpected.exists())

    def test_exact_duplicate_counts_include_reverse_seams(self):
        from collections import Counter

        sys.path.insert(0, str(ROOT / "scripts"))
        self.addCleanup(sys.path.pop, 0)
        from lab_screen import count_controls

        points, seams = Counter(), Counter()
        a, b = [.25, .25], [.5, .5]
        count_controls({"observations": [{"uv": a}], "seams": [
            {"neighbor": "B:", "uv": a, "neighborUV": b},
        ]}, "A:", points, seams)
        count_controls({"seams": [
            {"neighbor": "A:", "uv": b, "neighborUV": a},
        ]}, "B:", points, seams)
        self.assertEqual(sorted(points.values()), [2, 3])
        self.assertEqual(list(seams.values()), [2])
