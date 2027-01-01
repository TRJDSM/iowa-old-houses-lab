import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import west_packet as wp


class WestPacket(unittest.TestCase):
    def test_cache_reuse_and_reject_changed_image(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(wp.cache, "ROOT", Path(tmp)), \
                patch.object(wp.cache, "guard"), patch.object(wp.cache, "RESERVE", 1):
            out = io.BytesIO()
            Image.new("RGB", (3000, 3139), "white").save(out, "JPEG")
            data = out.getvalue()
            spec = dict(sha256=hashlib.sha256(data).hexdigest(), width=3000, height=3139,
                        extent=dict(xmin=0, xmax=3000, ymin=0, ymax=3139), url="test")
            wp.cache.store({"type": "https", "url": "test"}, "jpg", io.BytesIO(data), len(data))
            local = wp.local_images({"1930": spec})
            with patch.object(wp.cache, "fetch", side_effect=AssertionError):
                _, result = wp.aerial("1930", spec, local, True)
                self.assertEqual(result["bounds_3857"], [1080, 1329, 2330, 2379])
                self.assertIsNone(wp.aerial("1950", spec, local, False))
                spec["sha256"] = "bad"
                with self.assertRaises(ValueError):
                    wp.aerial("1930", spec, local, False)

    def test_no_network_or_unrelated_files(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(wp.cache, "guard"), \
                patch.object(wp, "local_images", return_value={}), \
                patch.object(wp.lab_inventory, "inventory", return_value={}), \
                patch.object(wp, "scan", return_value=(b"fixture", {})), \
                patch.object(wp.cache, "fetch", side_effect=AssertionError), \
                patch.object(wp.tempfile, "mkdtemp", return_value=tmp):
            with zipfile.ZipFile(wp.build()) as z:
                self.assertEqual(z.namelist(), ["sheet-182.jpg", "sheet-183.jpg", "sources.json"])
                self.assertEqual(len(json.loads(z.read("sources.json"))), 2)

    def test_new_aerial_extent_and_failure_without_archive(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(wp.cache, "guard"), \
                patch.object(wp, "local_images", return_value={}), \
                patch.object(wp.lab_inventory, "inventory", side_effect=AssertionError), \
                patch.object(wp.tempfile, "mkdtemp", return_value=tmp):
            photo = Path(tmp) / "a.jpg"
            im = Image.new("RGB", (2136, 1794), "white")
            im.paste("black", (0, 0, 64, 64))
            im.save(photo)
            meta = Path(tmp) / "info.json"
            extent = dict(xmin=-10420698, ymin=5100001, xmax=-10419630, ymax=5100898,
                          spatialReference=dict(wkid=102100, latestWkid=3857))
            def fetch(url, kind, limit):
                if kind == "json":
                    if "1950" in url:
                        extent["xmax"] += 100
                    meta.write_text(json.dumps(dict(width=2136, height=1794, extent=extent,
                        href="https://ortho.gis.iastate.edu/arcgis/rest/test.jpg")))
                    return {"path": str(meta), "sha256": wp.cache.digest(meta)}
                return {"path": str(photo)}
            with patch.object(wp.cache, "fetch", side_effect=fetch) as mock_fetch:
                with zipfile.ZipFile(wp.build(fetch=True, aerials_only=True)) as z:
                    self.assertEqual(mock_fetch.call_count, 3)
                    self.assertEqual(z.read("aerial-1930.jpg"), photo.read_bytes())
                    self.assertIn("coverage", json.loads(z.read("status.json"))["errors"]["1950"])
                    self.assertEqual(json.loads(z.read("sources.json"))["aerial-1930.jpg"]["bounds_3857"],
                                     [-10420698, 5100001, -10419630, 5100898])
                    self.assertNotIn("aerial-1950.jpg", z.namelist())
