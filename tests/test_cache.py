import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image

scripts = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(scripts))
spec = importlib.util.spec_from_file_location("cache", scripts / "lab-cache.py")
cache = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cache)
inventory = cache.lab_inventory
stem = "02629_01_1901-0026"
key = "g02629190101:" + stem


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.root = base / "cache"
        self.archive = base / "originals/one.zip"
        self.archive.parent.mkdir()
        settings = patch.multiple(cache, ROOT=self.root, ARCHIVES=self.archive.parent,
                                  RESERVE=1, CAP=10*cache.MIB)
        settings.start()
        self.addCleanup(settings.stop)
        buf = io.BytesIO()
        Image.new("L", (20, 18), 123).save(buf, format="JPEG2000")
        self.data = buf.getvalue()
        self.make()

    def make(self, *, count=1, **kwargs):
        row = dict(volume="1", scan_sequence=29, sheet_number=26,
                   file="Volume-1/Sheet-026.jp2", width=20, height=18,
                   loc_item="https://www.loc.gov/item/sanborn02629_003/",
                   loc_jpeg2000=inventory.PREFIX + key.replace(":", "/") + ".jp2",
                   bytes=len(self.data), sha256=hashlib.sha256(self.data).hexdigest())
        row.update(kwargs)
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=row.keys())
        writer.writeheader()
        writer.writerows([row]*count)
        with zipfile.ZipFile(self.archive, "w") as z:
            z.writestr("Sheet-inventory.csv", buf.getvalue())
            z.writestr(row["file"], self.data)

    def test_parts_share_bytes(self):
        first = cache.scan(key + ":a")
        self.assertFalse(first["cache_hit"])
        self.assertEqual(Path(first["path"]).read_bytes(), self.data)
        for source in (key, stem, key + ":b"):
            hit = cache.scan(source)
            self.assertTrue(hit["cache_hit"])
            self.assertEqual(hit["path"], first["path"])
            self.assertEqual(hit["request"], source)

    def test_unknown_identity(self):
        for bad in ("26", "Sheet-026", key + ":", key + ":c", "wrong:" + stem):
            with self.assertRaises(ValueError):
                cache.scan(bad)

    def test_duplicate(self):
        self.make(count=2)
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            cache.scan(stem)

    def test_missing_inventory(self):
        with zipfile.ZipFile(self.archive, "w") as z:
            z.writestr("Sheet-026.jp2", self.data)
        with self.assertRaises(KeyError):
            cache.scan(stem)

    def test_inconsistent(self):
        for change in [dict(count=0), dict(volume=2), dict(file="../Sheet-026.jp2"),
                       dict(bytes=1), dict(width=19), dict(sha256="0"*64),
                       dict(loc_jpeg2000=""), dict(sheet_number=25)]:
            with self.subTest(change=change):
                self.make(**change)
                with self.assertRaises(ValueError):
                    cache.scan(stem)
                self.assertEqual(cache.cached_size(), 0)

    def test_changed_inventory(self):
        cache.scan(stem)
        self.make(height=12)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            cache.scan(stem)

    def test_corrupt(self):
        first = cache.scan(stem)
        p, m = Path(first["path"]), Path(first["metadata"])
        p.write_bytes(self.data[:-1] + bytes([self.data[-1] ^ 1]))
        with self.assertRaises(RuntimeError):
            cache.scan(stem)
        meta = json.loads(m.read_text())
        meta["sha256"] = cache.digest(p)
        m.write_text(json.dumps(meta))
        with self.assertRaises(ValueError):
            cache.scan(stem)
        m.unlink()
        with self.assertRaisesRegex(RuntimeError, "Incomplete"):
            cache.scan(stem)

    def test_interrupted_install(self):
        replace = cache.os.replace

        def interrupt(a, b):
            if b.suffix == ".meta":
                raise OSError("simulated interruption")
            replace(a, b)

        with patch.object(cache.os, "replace", interrupt), self.assertRaises(OSError):
            cache.scan(stem)
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertFalse(cache.scan(stem)["cache_hit"])

    def test_busy(self):
        (self.root / ".writer.lock").mkdir(parents=True)
        with self.assertRaises(FileExistsError):
            cache.scan(stem)

    def test_cache_cannot_write_in_archives(self):
        with patch.object(cache, "ROOT", self.archive.parent), self.assertRaisesRegex(RuntimeError, "outside"):
            cache.scan(stem)

    def test_storage(self):
        with patch.object(cache, "RESERVE", 10**20), self.assertRaisesRegex(RuntimeError, "disk"):
            cache.scan(stem)
        self.root.mkdir()
        (self.root / "other").write_bytes(self.data)
        with patch.object(cache, "CAP", 2*cache.MIB + len(self.data)), self.assertRaisesRegex(RuntimeError, "cap"):
            cache.scan(stem)
