#!/usr/bin/env python3
"""Bounded, checksum-verified public source cache; never evicts or overwrites files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from urllib.parse import urlsplit, parse_qsl
from urllib.request import urlopen, Request
import zipfile

import lab_inventory

GIB = 1024 ** 3
MIB = 1024 ** 2
ROOT = Path(os.environ.get("OIH_CACHE_DIR", "~/oih-cache")).expanduser().resolve()
ARCHIVES = Path(os.environ.get("OIH_ARCHIVE_DIR", "~/oih-data/archives")).expanduser().resolve()
RESERVE = int(float(os.environ.get("OIH_RESERVE_GIB", "8")) * GIB)
CAP = int(float(os.environ.get("OIH_CACHE_GIB", "6")) * GIB)
HOSTS = {"tile.loc.gov", "www.loc.gov", "loc.gov", "ortho.gis.iastate.edu", "services3.arcgis.com"}

def existing_parent(p):
    while not p.exists():
        p = p.parent
    return p

def cached_size():
    # Propagate unreadable directories instead of silently undercounting them.
    def size(directory):
        total = 0
        for p in directory.iterdir():
            if p.is_symlink():
                raise RuntimeError("Unexpected cache symlink")
            total += size(p) if p.is_dir() else p.stat().st_size
        return total
    return size(ROOT) if ROOT.exists() else 0

def status():
    return {"cache": str(ROOT), "archives": str(ARCHIVES),
            "cache_bytes": cached_size(), "cache_cap_bytes": CAP,
            "mac_free_bytes": shutil.disk_usage(Path.home()).free,
            "cache_volume_free_bytes": shutil.disk_usage(existing_parent(ROOT)).free,
            "reserve_bytes": RESERVE,
            "zip_count": len(list(ARCHIVES.glob("*.zip")))}

def guard(extra=0):
    if ROOT.is_relative_to(ARCHIVES) or ROOT.is_relative_to(Path.home() / "oih-data/reference"):
        raise RuntimeError("Keep cache outside source directories")
    s = status()
    if RESERVE <= 0 or CAP <= 0 or extra < 0:
        raise ValueError("Invalid cache limits")
    # Allow additional headroom for metadata and temporary filesystem overhead.
    need = extra + 2 * MIB
    if min(s["mac_free_bytes"], s["cache_volume_free_bytes"]) < RESERVE + need:
        raise RuntimeError("Insufficient disk headroom; stop and free space safely")
    if s["cache_bytes"] + need > CAP:
        raise RuntimeError("Cache cap reached; review regenerable files or use another drive")

def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(MIB), b""):
            h.update(chunk)
    return h.hexdigest()

def validate(p, kind):
    with p.open("rb") as f:
        head = f.read(16)
    valid = {
        "jpg": head.startswith(b"\xff\xd8\xff"),
        "jpeg": head.startswith(b"\xff\xd8\xff"),
        "jp2": head.startswith(b"\x00\x00\x00\x0cjP  \r\n\x87\n") or head.startswith(b"\xff\x4f\xff\x51"),
        "png": head.startswith(b"\x89PNG\r\n\x1a\n"),
        "tif": head.startswith((b"II*\x00", b"MM\x00*")),
        "tiff": head.startswith((b"II*\x00", b"MM\x00*")),
        "json": bool(head.strip())
    }.get(kind, False)
    if not valid:
        raise ValueError("Unexpected file signature: " + kind)
    if kind == "json":
        with p.open(encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and "error" in data:
            raise ValueError("GIS returned an error object")

def paths(identity, kind):
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    return ROOT / (key + "." + kind), ROOT / (key + ".json.meta")

def verify_archive(p, identity, size, sha):
    if identity["type"] != "archive":
        return
    from PIL import Image
    if size != identity["bytes"] or sha != identity["sha256"]:
        raise ValueError("Archive length or SHA-256 differs from inventory")
    with Image.open(p) as image:
        if image.format != "JPEG2000" or image.size != (identity["width"], identity["height"]):
            raise ValueError("JP2 dimensions or format differ from inventory")


def hit(identity, kind):
    p, m = paths(identity, kind)
    if p.is_symlink() or m.is_symlink():
        raise RuntimeError("Unexpected cache symlink")
    if not (p.exists() or m.exists()):
        return None
    if not (p.is_file() and m.is_file()):
        raise RuntimeError("Incomplete cache entry; inspect manually")
    meta = json.loads(m.read_text(encoding="utf-8"))
    if (meta["kind"] != kind or meta["identity"] != identity
            or meta["bytes"] != p.stat().st_size or meta["sha256"] != digest(p)):
        raise RuntimeError("Cache checksum mismatch; inspect manually")
    validate(p, kind)
    verify_archive(p, identity, meta["bytes"], meta["sha256"])
    return {"path": str(p), "metadata": str(m), "cache_hit": True, "sha256": meta["sha256"]}

def store(identity, kind, stream, limit):
    guard(limit)
    ROOT.mkdir(parents=True, exist_ok=True)
    p, m = paths(identity, kind)
    lock = ROOT / ".writer.lock"
    # One cooperating writer across the entire cap, including on external exFAT drives.
    # A crashed writer leaves a visible lock for inspection, never automatic removal.
    lock.mkdir()
    tmp = meta_tmp = None
    installed = False
    try:
        found = hit(identity, kind)
        if found:
            return found
        guard(limit)  # Recount after acquiring the shared write lock.
        fd, name = tempfile.mkstemp(dir=ROOT, prefix=".partial-")
        tmp = Path(name)
        total = 0
        h = hashlib.sha256()
        with os.fdopen(fd, "wb") as out:
            while True:
                buf = stream.read(MIB)
                if not buf:
                    break
                total += len(buf)
                if total > limit:
                    raise RuntimeError("Source exceeds bounded download limit")
                if min(shutil.disk_usage(ROOT).free, shutil.disk_usage(Path.home()).free) < RESERVE + len(buf) + MIB:
                    raise RuntimeError("Disk reserve reached")
                out.write(buf)
                h.update(buf)
        validate(tmp, kind)
        verify_archive(tmp, identity, total, h.hexdigest())
        meta = {"identity": identity, "kind": kind, "bytes": total,
                "sha256": h.hexdigest(), "cached_utc": datetime.now(timezone.utc).isoformat()}
        fd2, name2 = tempfile.mkstemp(dir=ROOT, prefix=".partial-meta-")
        meta_tmp = Path(name2)
        with os.fdopen(fd2, "w", encoding="utf-8") as out:
            json.dump(meta, out, indent=2)
        guard(0)
        if p.exists() or m.exists() or p.is_symlink() or m.is_symlink():
            raise RuntimeError("Destination unexpectedly exists; inspect manually")
        os.replace(tmp, p)
        installed = True
        os.replace(meta_tmp, m)
        return {"path": str(p), "metadata": str(m), "cache_hit": False, "sha256": meta["sha256"]}
    except Exception:
        if installed and not m.exists():
            p.unlink(missing_ok=True)
        raise
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
        if meta_tmp is not None:
            meta_tmp.unlink(missing_ok=True)
        lock.rmdir()

def check_url(url):
    u = urlsplit(url)
    if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password or u.port not in (None, 443):
        raise ValueError("Only supported public HTTPS sources are allowed")
    if any(k.lower() in {"token", "key", "api_key", "apikey", "access_token", "signature", "sig"} for k, _ in parse_qsl(u.query)):
        raise ValueError("Do not cache credential-bearing URLs")

def fetch(url, kind, max_mib):
    check_url(url)
    if max_mib <= 0:
        raise ValueError("max-mib must be positive")
    ident = {"type": "https", "url": url, "kind": kind}
    found = hit(ident, kind)
    if found:
        return found
    limit = max_mib * MIB
    guard(limit)
    with urlopen(Request(url, headers={"User-Agent": "OIH-Lab/2.0 research cache"}), timeout=35) as response:
        check_url(response.geturl())
        n = response.headers.get("Content-Length")
        if n is not None and int(n) > limit:
            raise RuntimeError("Content-Length exceeds download limit")
        return store(ident, kind, response, limit)

def scan(source):
    index = lab_inventory.inventory(ARCHIVES)
    ident = lab_inventory.resolve(source, index, lab_inventory.placements())
    result = hit(ident, "jp2")
    if not result:
        guard(ident["bytes"])
        with zipfile.ZipFile(ARCHIVES / ident["archive"]) as z, z.open(ident["member"]) as f:
            result = store(ident, "jp2", f, ident["bytes"])
    return dict(result, request=source, scan=ident["source"], member=ident["member"])

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("audit")
    sub.add_parser("status")
    sub.add_parser("check")
    a = sub.add_parser("scan")
    a.add_argument("source")
    a = sub.add_parser("fetch")
    a.add_argument("url")
    a.add_argument("--kind", choices=["jpg", "jp2", "png", "json", "tif"], required=True)
    a.add_argument("--max-mib", type=int, default=32)
    args = p.parse_args()
    if args.cmd == "audit":
        result = lab_inventory.audit(ARCHIVES)
    elif args.cmd == "check":
        if (ROOT / ".writer.lock").exists() or any(ROOT.glob(".partial-*")):
            raise RuntimeError("Cache busy or interrupted write; inspect before resuming")
        guard()
        result = {"ready": True, **status()}
    else:
        result = status() if args.cmd == "status" else scan(args.source) if args.cmd == "scan" else fetch(args.url, args.kind, args.max_mib)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Cache stopped: " + str(exc), file=sys.stderr)
        sys.exit(1)
