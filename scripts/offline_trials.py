"""Compare saved survey groups locally. No network, map changes or release decisions."""
import argparse
import json
from pathlib import Path

from lab_fast_check import SOURCES, GRID, WEB, compare, grid, indexed, score

ROOT = Path(__file__).resolve().parents[1]
SCREENS = SOURCES + ("data/controls/north-screen-01.json", "data/controls/west-screen-01.json")
EAST = "docs/runs/20261222T062644Z-east-residential/observations.json"
GROUPS = (
    ("20261227T080928Z-highland-park/highland", False),
    ("20261227T082126Z-outstanding-controls/outstanding", True),
    ("20261227T083257Z-south-residential/south", True),
    ("20261228T233753Z-valley-junction/valley", True),
)
# Bounded work list. Never discover or fit arbitrary tracker entries.
DEFAULT = "35 80 160b 162 163 183 191 192 196 199 208a 208b 213a 226 227 228 237a 237b".split()


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def label(row):
    return str(row["sheet"]) + (row["part"] or "")


def convert(row, east):
    base = row["models"]["original"]
    if east:
        observations = [(p["feature"], p["role"], p["uv"], p["targetParcel"], p["targetLonLat"])
                        for p in row["observations"]]
        checks = [p["feature"] for p in base["check"]["residuals"]]
        if checks != [name for name, role, *_ in observations if role == "check"]:
            raise ValueError(f"archived check list differs ({len(checks)} retained)")
        error = base["check"]["metrics"]["rmse"]
    else:
        observations = [(p["name"], role, p["cropUV"], p["parcelObjectID"], p["parcelVertexLonLat"])
                        for role, points in row["groups"].items() for p in points]
        error = base["check"]["rmse"]
    return dict(anchorBefore=base["anchors"], region=row["crop"] if east else row["region"],
                observations=[dict(feature=name, role={"fit": "fit", "check": "holdout"}[role],
                                   uv=uv, parcelOID=oid, lonLat=target)
                              for name, role, uv, oid, target in observations],
                models={"original": {"holdoutRMSE_m": error}})


def sources(load, wanted):
    entries, joins = {}, {}

    def add(key, path, item):
        if key in entries:
            raise ValueError("Duplicated controls for " + key)
        entries[key] = (path, item)

    def pair(feature, a, b, u, v):
        for k, n, x, y in ((a, b, u, v), (b, a, v, u)):
            if k in wanted.values():
                joins.setdefault(k, []).append(dict(neighbor=n, feature=feature, kind="point",
                                                    uv=x, neighborUV=y, neighborRotationCW=0))

    for path in SCREENS:
        for item in load(path)["entries"]:
            if item["key"] in wanted.values() and item.get("observations"):
                add(item["key"], path, dict(item, region=item["source"].rsplit("/", 4)[-4]))
    data = load(EAST)
    for name, row in data["records"].items():
        if name in wanted:
            if row["source"]["key"] != wanted[name] or row["source"]["anchors"] != row["models"]["original"]["anchors"]:
                raise ValueError("East control identity mismatch")
            try:
                entry = convert(row, True)
            except ValueError as exc:
                entry = {"skip": str(exc)}
            add(wanted[name], EAST, entry)
    for seam in data["seams"]:
        a, b = seam["left"], seam["right"]
        pair(seam["feature"], a["key"], b["key"], a["uv"], b["uv"])
    for prefix, has_joins in GROUPS:
        stem = "docs/runs/" + prefix
        path = stem + "-observations.json"
        for name, row in load(path)["measurements"].items():
            if name in wanted:
                add(wanted[name], path, convert(row, False))
        if has_joins:
            for seam in load(stem + "-joins.json")["relative"]:
                pair(seam["feature"], seam["left"], seam["right"],
                     seam["leftCropUV"], seam["rightCropUV"])
    for key, seams in joins.items():
        if key in entries:
            entries[key][1].setdefault("seams", []).extend(seams)
    return entries


def evaluate(item, tracker, locked):
    points = item["observations"]
    fits = [p for p in points if p["role"] == "fit"]
    checks = [p for p in points if p["role"] == "holdout"]
    if len({tuple(p["uv"]) for p in points}) != len(points):
        raise ValueError("Repeated scan control")
    if {tuple(p["lonLat"]) for p in fits} & {tuple(p["lonLat"]) for p in checks}:
        raise ValueError("Repeated target across fit and check")
    result = score(item, locked)
    result["shared_parcel_ids"] = sorted({p["parcelOID"] for p in fits} &
                                         {p["parcelOID"] for p in checks})
    # Unapproved neighbors are only stress tests. Include off-mask picks as
    # geometric warnings, never as evidence of visible continuity.
    witnesses = {}
    for seam in item.get("seams", []):
        k = seam["neighbor"]
        if k in locked or seam["kind"] != "point" or seam["neighborRotationCW"] != 0:
            continue
        neighbor = tracker[k]
        if neighbor["status"] == "rejected":
            continue
        witnesses.setdefault(k, []).append((seam["feature"], seam["uv"],
                                            grid(neighbor["currentAnchors"], seam["neighborUV"])))
    for trial in result["trials"].values():
        trial["witnesses"] = {}
        for k, samples in witnesses.items():
            value = compare(samples, item["anchorBefore"], trial["trial_anchors_lat_lon"])
            trial["witnesses"][k] = dict(status=tracker[k]["status"], **value)
            if value["regressions"]:
                trial["flags"].append("check neighbor " + label(tracker[k]))
    return result


def west_outline(row, tracker, load):
    """Keep the owner's screenshot separate from surveyed controls, even after approval."""
    path = "docs/runs/20261231-offline-trials/west-joins.json"
    data = load(path)
    neighbor = tracker[data["left"]]
    if data["right"] != row["key"] or label(neighbor) != "182" or len(data["relative"]) != 4:
        raise ValueError("Unexpected west outline record")
    samples = [(s["feature"], s["rightCropUV"], grid(neighbor["currentAnchors"], s["leftCropUV"]))
               for s in data["relative"]]
    for trial in row["trials"].values():
        value = compare(samples, row["original_anchors_lat_lon"], trial["trial_anchors_lat_lon"])
        trial["west_outline_approx"] = dict(source=path, status=neighbor["status"], **value)
        if value["regressions"]:
            trial["flags"].append("E 9th outline regression vs 182")


def walker_vectors(row, item, tracker, load):
    """Opposing corners are separated by Walker. Compare vectors, never snap them together."""
    north = load(EAST)["records"]["192"]
    key = north["source"]["key"]
    fixed = tracker[key]
    if fixed["status"] == "rejected" or north["crop"] != "full":
        return
    def target(p):
        return grid(fixed["currentAnchors"], p["uv"])
    def xy(ll):
        return GRID.transform(*WEB.transform(*ll))
    samples = []
    for side, suffix in (("SW", "northwest"), ("SE", "northeast")):
        a = next(p for p in item["observations"] if p["feature"] == "E 11th / Walker " + side)
        b = next(p for p in north["observations"] if p["feature"] == "Walker-E 11th " + suffix)
        # Estimate the expected south corner from the north pick plus parcel separation.
        south = target(b) - xy(b["targetLonLat"]) + xy(a["lonLat"])
        samples.append(("Walker " + side, a["uv"], south))
    for trial in row["trials"].values():
        vector = compare(samples, item["anchorBefore"], trial["trial_anchors_lat_lon"])
        trial["walker_192_vector"] = dict(status=fixed["status"], **vector)
        if vector["regressions"]:
            trial["flags"].append("Walker vector regression")


def west_edge(row, load):
    """Trace eight small ink samples in 183's old 600 x 707 preview. No image classification."""
    import numpy as np
    from lab_coordinates import viewer_web
    from lab_fast_check import CORNERS

    scan = next(s for s in load("data/baseline-1901.json")["sheets"] if s["id"] + ":" == row["key"])
    original = scan["k"]
    if original[2:5] != [[.244, .958], [.244, .346], [.058, .346]]:
        raise ValueError("183 mask changed")
    trial = original[:3] + [[.244, .65], [0., .65], [0., .58]] + original[4:]
    boxes = [[63, 274, 70, 293], [78, 274, 85, 293], [97, 277, 105, 297],
             [131, 277, 138, 296], [56, 311, 73, 317], [75, 364, 81, 377],
             [37, 403, 46, 420], [91, 409, 101, 421]]
    samples = np.array([[(x, y) for x in (w, e) for y in (n, s)]
                        for w, n, e, s in boxes]) / [600, 707]

    def inside(poly):
        x, y = samples.transpose(2, 0, 1)
        hit = np.zeros_like(x, dtype=bool)
        for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
            if b != d:
                hit ^= ((b > y) != (d > y)) & (x < a + (c - a) * (y - b) / (d - b))
        return int(hit.all(axis=1).sum())

    k = "g02629190102:02629_02_1901-0182:"
    neighbor = indexed(load("data/placement-tracker.json")["entries"])[k]
    mask = next(s["k"] for s in load("data/baseline-1901.json")["sheets"] if s["id"] + ":" == k)
    axes = viewer_web(row["trials"]["affine"]["trial_anchors_lat_lon"], CORNERS)
    projected = (viewer_web(neighbor["currentAnchors"], mask) - axes[0]) @ np.linalg.inv(axes[1:] - axes[0])
    return dict(preview="data/history/2026-12-17/previews/183-similarity.jpg",
                boxes_px=boxes, original_mask=original, draft_mask=trial,
                original_all_corners=inside(original), draft_all_corners=inside(trial),
                neighbor_182_footprint_only=inside(projected.tolist()),
                warning="Sample corners only. Inspect 182 ownership, duplicates and both live renderer paths.")


def west_preview(row, directory):
    """Read just two authenticated JP2 members. Return a local diagnostic, never a viewer patch."""
    import hashlib
    import io
    import zipfile
    import lab_inventory
    from PIL import Image

    index = lab_inventory.inventory(directory)
    keys = lab_inventory.placements()
    def scan(key):
        ident = lab_inventory.resolve(key, index, keys)
        with zipfile.ZipFile(directory / ident["archive"]) as z:
            raw = z.read(ident["member"])
        if hashlib.sha256(raw).hexdigest() != ident["sha256"]:
            raise ValueError("Archive hash mismatch for " + key)
        with Image.open(io.BytesIO(raw), formats=["JPEG2000"]) as im:
            if im.size != (ident["width"], ident["height"]):
                raise ValueError("Scan dimensions changed")
            im.reduce = 1
            im.load()
            return im.convert("RGB")

    return panels(row, scan, read)


def panels(row, scan, load):
    """Align the two *unmasked* scans to the same trial frame, then compare 183 masks."""
    import numpy as np
    from PIL import Image, ImageDraw
    from lab_coordinates import viewer_web
    from lab_fast_check import CORNERS

    if "west_edge" not in row:
        raise ValueError("183 trial unavailable")
    edge = row["west_edge"]
    west = "g02629190102:02629_02_1901-0182:"
    tr = indexed(load("data/placement-tracker.json")["entries"])[west]
    base = next(s for s in load("data/baseline-1901.json")["sheets"] if s["id"] + ":" == west)
    if tr["currentAnchors"] != base["a"] or base["r"] != "full" or tr["status"] != "deferred":
        raise ValueError("Recheck 182 before comparing")
    dest = row["trials"]["affine"]["trial_anchors_lat_lon"]
    # Four times the archived 600 x 707 diagnostic, crop x=0..190, y=225..475.
    size, offset, scale = (760, 1000), np.array([0, 900]), np.array([2400, 2828])
    def extract(key, anchors):
        im = scan(key)
        if abs(im.width / im.height - 600 / 707) > .02:
            raise ValueError("Unexpected scan aspect")
        axes = viewer_web(anchors, CORNERS)
        world = viewer_web(dest, (CORNERS + offset) / scale)
        px = (world - axes[0]) @ np.linalg.inv(axes[1:] - axes[0]) * im.size
        matrix = np.column_stack([(px[1:] - px[0]).T, px[0]])
        return im.transform(size, Image.Transform.AFFINE, tuple(matrix.ravel()),
                            Image.Resampling.BILINEAR, fillcolor="#e2e8ed")

    def masked(im, polygon):
        mask = Image.new("L", size)
        points = (np.asarray(polygon) * scale - offset).round().astype(int)
        ImageDraw.Draw(mask).polygon([tuple(p) for p in points.tolist()], fill=255)
        return Image.composite(im, Image.new("RGB", size, "#e2e8ed"), mask)

    a = extract(west, tr["currentAnchors"])
    b = extract(row["key"], dest)
    images = [a, b, masked(b, edge["original_mask"]), masked(b, edge["draft_mask"])]
    labels = ["182  /  unmasked at original", "183  /  unmasked at trial",
              "183  /  trial with original mask", "183  /  trial with draft mask"]
    out = Image.new("RGB", (1550, 2100), "#152637")
    for i, (im, text) in enumerate(zip(images, labels)):
        x, y = 10 + i % 2 * 770, 10 + i // 2 * 1040
        out.paste(im, (x, y + 30))
        ImageDraw.Draw(out).text((x + 6, y + 5), text, fill="white")
    return out


def leads(rows):
    for name, r in rows.items():
        clean = [model for model, t in r.get("trials", {}).items()
                 if set(t["flags"]) <= {"needs join evidence"} and not r["shared_parcel_ids"]]
        if clean and r["fit_count"] >= 5:
            yield name, clean


def run(names=DEFAULT, load=read):
    tracker = indexed(load("data/placement-tracker.json")["entries"])
    ratings = indexed(load("data/placement-confidence.json")["entries"])
    baseline = indexed(dict(key=s["id"] + ":" + (s.get("part") or ""), **s)
                       for s in load("data/baseline-1901.json")["sheets"])
    locks = indexed(load("data/approved-anchors.json")["approvals"])
    locked = {k: r["anchors"] for k, r in locks.items()}
    if locked != {k: r["currentAnchors"] for k, r in tracker.items() if r["status"] == "approved"}:
        raise ValueError("Approval lock mismatch")
    names = list(dict.fromkeys(names))
    wanted = {label(r): k for k, r in tracker.items() if label(r) in names and r["status"] == "deferred"}
    if len(wanted) != sum(label(r) in names and r["status"] == "deferred" for r in tracker.values()):
        raise ValueError("Ambiguous sheet label")
    entries = sources(load, wanted)
    rows = {}
    for name in names:
        key = wanted.get(name)
        row = rows[name] = {"key": key}
        if not key:
            row["skip"] = "unknown or not deferred"
        elif key not in entries:
            row["skip"] = "no supported pairs"
        else:
            sheet, base = tracker[key], baseline[key]
            path, item = entries[key]
            row.update(source=path, confidence=ratings[key]["confidence"], prior_note=sheet["note"])
            if "skip" in item:
                row.update(item)
                continue
            if not (sheet["currentAnchors"] == sheet["originalAnchors"] == base["a"] == item["anchorBefore"]
                    and base["r"] == item.get("region", "full")):
                row["skip"] = "source anchors or region differ"
                continue
            try:
                row.update(evaluate(item, tracker, locked))
                if name == "183":
                    walker_vectors(row, item, tracker, load)
                    west_outline(row, tracker, load)
                    if "affine" in row["trials"]:
                        row["west_edge"] = west_edge(row, load)
            except ValueError as exc:
                row.pop("trials", None)
                row["skip"] = str(exc)
    return rows


def summary(rows):
    print("Saved parcel checks in metres. Lowest replay error only. Coverage and independent evidence required.")
    for n, models in leads(rows):
        print("Inspect", n, "/".join(models), "| no sampled regression, still unverified")
    for name, r in rows.items():
        if "skip" in r:
            print(name, "skipped", r["skip"])
            continue
        model, t = min(r["trials"].items(), key=lambda pair: pair[1]["held"]["after_m"])
        h = t["held"]
        if r["shared_parcel_ids"]:
            print(name, "shared parcel IDs across fit and checks")
        print(name, r["confidence"], model, f"{h['before_m']:.2f} -> {h['after_m']:.2f}",
              "|", ", ".join(t["flags"]) or "inspect independent evidence")


def checkpoint_one(name, destination):
    """Persist one diagnostic and reuse it only with identical inputs."""
    import hashlib
    import os
    import platform
    import tempfile
    import time
    import numpy
    import pyproj

    if not __import__("re").fullmatch(r"[0-9]{1,3}[a-z]?[0-9]?", name):
        raise ValueError("Supply one exact sheet label")
    destination = Path(destination).expanduser()
    # Reports remain private, outside the tracked repository.
    if destination.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("Checkpoint must be outside the repository")
    if not destination.parent.is_dir():
        raise ValueError("Checkpoint parent must already exist")

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    runtime = {
        "python": platform.python_version(), "numpy": numpy.__version__,
        "pyproj": pyproj.__version__, "proj": pyproj.proj_version_str,
        "epsg_db": pyproj.database.get_database_metadata("EPSG.VERSION"),
    }
    code = {p: digest(ROOT / "scripts" / p) for p in (
        "offline_trials.py", "lab_fast_check.py", "lab_coordinates.py", "lab_transform.py")}
    if destination.exists():
        saved = json.loads(destination.read_text(encoding="utf-8"))
        if (saved.get("sheet") != name or saved.get("runtime") != runtime
                or saved.get("code_sha256") != code
                or not saved.get("input_sha256")
                or any(digest(ROOT / p) != v for p, v in saved["input_sha256"].items())):
            raise ValueError("Checkpoint inputs changed. Use a new checkpoint path; preserve the prior result.")
        return saved, True

    inputs, data = {}, {}

    def load(path):
        if path not in data:
            raw = (ROOT / path).read_bytes()
            inputs[path] = hashlib.sha256(raw).hexdigest()
            data[path] = json.loads(raw)
        return data[path]

    start = time.monotonic()
    row = run([name], load)[name]
    packet = dict(sheet=name, runtime=runtime, code_sha256=code,
                  input_sha256=inputs, diagnostic=row,
                  elapsed_seconds=round(time.monotonic() - start, 4),
                  release_authorized=False)
    # Publish a complete local receipt atomically. Never overwrite an older receipt.
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent,
                                         prefix=".sheet-", delete=False) as f:
            temp = Path(f.name)
            json.dump(packet, f, allow_nan=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.link(temp, destination)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
    return packet, False


def print_checkpoint(packet, reused):
    """Small review brief. The full numeric output remains in the receipt."""
    row = packet["diagnostic"]
    print(packet["sheet"], "reused" if reused else "fresh", "offline diagnostic")
    if row.get("skip"):
        print("STOP:", row["skip"])
        return
    if not row.get("trials"):
        print("STOP: no usable models")
        return
    for model, trial in row["trials"].items():
        held, joins = trial["held"], trial["joins"]
        seam = f'{joins["before_m"]:.2f}->{joins["after_m"]:.2f} m' if joins else "missing"
        print(f'{model}: held {held["before_m"]:.2f}->{held["after_m"]:.2f} m; '
              f'locked joins {seam}; {", ".join(trial["flags"]) or "no sampled regression"}')
    if row.get("shared_parcel_ids"):
        print("Shared parcel identifiers across fit and held checks.")
    print("STOP: independent geographic and rendered coverage review required. No publication.")
    print(f'Local computation {packet["elapsed_seconds"]:.4f}s; usage percentage unavailable here.')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", nargs="*", default=DEFAULT)
    parser.add_argument("--json", action="store_true", help="Exact trial anchors, errors and warnings")
    parser.add_argument("--west-preview", action="store_true",
                        help="Create a private temporary PNG for 182/183 from local archive ZIPs")
    parser.add_argument("--checkpoint", type=Path,
                        help="One explicit sheet only; private JSON path outside the repository")
    args = parser.parse_args()
    if args.checkpoint:
        if len(args.sheets) != 1 or args.json or args.west_preview:
            parser.error("--checkpoint requires exactly one sheet and no other output mode")
        packet, reused = checkpoint_one(args.sheets[0], args.checkpoint)
        print_checkpoint(packet, reused)
        raise SystemExit(0)
    rows = run(args.sheets)
    if args.west_preview:
        import os
        import sys
        import tempfile
        archives = Path(os.environ.get("OIH_ARCHIVE_DIR", "~/oih-data/archives")).expanduser()
        if "west_edge" not in rows.get("183", {}):
            parser.error("Include deferred sheet 183 for the preview")
        image = west_preview(rows["183"], archives)
        with tempfile.NamedTemporaryFile(suffix=".png", prefix="west183-", delete=False) as out:
            image.save(out, format="PNG")
            print("Local diagnostic only", out.name, file=sys.stderr)
    if args.json:
        print(json.dumps(rows, allow_nan=False))
    else:
        summary(rows)
