"""Validated index of the Des Moines 1901 LOC packages. No image extraction."""
import csv
import io
import json
from pathlib import Path
import re
import zipfile

BASE = Path(__file__).resolve().parents[1] / "data/baseline-1901.json"
PREFIX = "https://tile.loc.gov/storage-services/service/gmd/gmd415m/g4154m/g4154dm/"
SPECIAL = {"Title-page": "titl", "Street-index": "ind1", "Index-map": "0000"}


def placements():
    sheets = json.loads(BASE.read_text())["sheets"]
    keys = {s["id"] + ":" + s.get("part", "") for s in sheets}
    if len(keys) != len(sheets):
        raise ValueError("Duplicate placement")
    return keys


def record(row, archive, members):
    volume = row["volume"]
    if volume not in ("1", "2"):
        raise ValueError("Invalid volume")
    member = row["file"]
    number = row["sheet_number"]
    if number:
        if not re.fullmatch(r"[1-9][0-9]{0,2}", number):
            raise ValueError("Invalid sheet number")
        label = f"Sheet-{int(number):03d}"
        suffix = f"{int(number):04d}"
    else:
        label = Path(member).stem
        suffix = SPECIAL[label]
    # Require agreement between the LOC identity, volume, inventory and exact path.
    group = f"g0262919010{volume}"
    stem = f"02629_0{volume}_1901-{suffix}"
    url = row["loc_jpeg2000"]
    if (url != f"{PREFIX}{group}/{stem}.jp2"
            or member != f"Volume-{volume}/{label}.jp2"
            or row["loc_item"] != f"https://www.loc.gov/item/sanborn02629_00{int(volume)+2}/"):
        raise ValueError(f"Conflicting inventory identity: {member}")
    info = members[member]
    size, w, h = (int(row[k]) for k in ("bytes", "width", "height"))
    if (size != info.file_size or not 0 < size <= 64 * 1024**2
            or min(w, h) <= 0 or w*h > 80_000_000
            or not re.fullmatch("[0-9a-f]{64}", row["sha256"])):
        raise ValueError(f"Invalid metadata: {member}")
    return dict(type="archive", archive=archive.name, member=member,
                source=group + ":" + stem, url=url, volume=volume,
                sequence=int(row["scan_sequence"]), bytes=size, width=w, height=h,
                sha256=row["sha256"], crc32=info.CRC)


def inventory(directory):
    index = {}
    sequences = set()
    for archive in sorted(directory.glob("*.zip")):
        with zipfile.ZipFile(archive) as z:
            members = {i.filename: i for i in z.infolist()}
            if len(members) != len(z.infolist()) or any(
                    i.filename != i.orig_filename for i in z.infolist()):
                raise ValueError(f"Ambiguous ZIP paths: {archive.name}")
            header = members["Sheet-inventory.csv"]
            if not 0 < header.file_size <= 1024**2:
                raise ValueError("Invalid inventory length")
            rows = csv.DictReader(io.StringIO(z.read(header).decode("utf-8-sig")), strict=True)
            if not rows.fieldnames or len(set(rows.fieldnames)) != len(rows.fieldnames):
                raise ValueError("Bad CSV header")
            seen = set()
            for row in rows:
                if None in row or None in row.values():
                    raise ValueError("Malformed inventory row")
                item = record(row, archive, members)
                seq = item["volume"], item["sequence"]
                key = item["source"]
                if key in index or seq in sequences or seq[1] <= 0:
                    raise ValueError(f"Ambiguous scan: {key}")
                index[key] = item
                sequences.add(seq)
                seen.add(item["member"])
            if not seen or seen != {m for m in members if m.lower().endswith(".jp2")}:
                raise ValueError(f"Incomplete inventory: {archive.name}")
    if not index:
        raise ValueError("No archive inventory")
    return index


def resolve(source, index, keys):
    if ":" not in source:
        matches = [k for k in index if k.split(":")[1] == source]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous LOC stem: {source}")
        return index[matches[0]]
    if source in keys:
        source = source.rsplit(":", 1)[0]
    if source not in index:
        raise ValueError(f"Unknown source or placement: {source}")
    return index[source]


def audit(directory):
    index, keys = inventory(directory), placements()
    scans = {resolve(k, index, keys)["source"] for k in keys}
    return dict(placements=len(keys), baseline_scans=len(scans), inventory_scans=len(index),
                archives=sorted({v["archive"] for v in index.values()}))
