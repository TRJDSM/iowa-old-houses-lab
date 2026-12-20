"""Measure supplied feature geometry against ordinary 1901 layer clipping."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from shapely import get_coordinate_dimension
from shapely.affinity import affine_transform
from shapely.errors import ShapelyError
from shapely.geometry import box, mapping, shape

from lab_clipping import SOURCE, UNIT, crop_rect, footprint
from lab_evidence import VERIFY
from lab_seams import validate_key
from pipeline import read_json, run

RECORD = VERIFY + "safari.json"
REPLAY_VIEWER = "7bf06210e198b0c6c93ca94ddfa660a86dc10e0c"
MAY = SOURCE + "0073:"
CLARK = SOURCE + "0063:"


def examples():
    base = {"frame": "full-source-uv", "region": "full", "provenance": VERIFY + "README.md"}
    return [
        dict(base, key=MAY, feature="Approximate bounds of yellow building south of May by 1500",
             geometry=mapping(box(.008, .167, .043, .224)),
             uncertainty="Conservative bounding box. Fractions describe the box only."),
        dict(base, key=MAY, feature="May building ink probe",
             geometry={"type": "Point", "coordinates": [.028, .202]},
             uncertainty="Recorded sample location within the approximate footprint."),
        dict(base, key=CLARK, feature="13th Street edge ink probe",
             geometry={"type": "Point", "coordinates": [.15, .018]},
             uncertainty="Single recorded sample. Extent of the street markings is unknown."),
    ]


def stage(feature, boundary):
    kind = feature.geom_type
    if boundary is None:
        return {"status": "unknown"}
    if kind == "Point":
        kept = boundary.covers(feature)
        return {"included": kept, "status": "fully retained" if kept else "completely excluded"}
    attribute = "area" if kind == "Polygon" else "length"
    units = "full-source UV squared" if kind == "Polygon" else "full-source UV length"
    if boundary.covers(feature):
        return {"status": "fully retained", "units": units, "retained": getattr(feature, attribute),
                "excluded": 0.0, "fraction_retained": 1.0}
    retained = getattr(feature.intersection(boundary), attribute)
    excluded = getattr(feature.difference(boundary), attribute)
    return {"status": ("completely excluded" if retained == 0 else
                       "fully retained" if excluded == 0 else "partially clipped"),
            "units": units,
            "retained": retained, "excluded": excluded, "fraction_retained": retained / (retained + excluded)}


def measure(spec, sheet, recordings):
    validate_key(spec["key"])
    if (spec["key"] != sheet["id"] + ":" + sheet.get("part", "") or
            spec["region"] != sheet.get("r", "full")):
        raise ValueError("Feature key or region disagrees with the placement")
    if any(not isinstance(spec[k], str) or not spec[k].strip()
           for k in ("feature", "provenance", "uncertainty")):
        raise ValueError("Supply feature identity, provenance and uncertainty")
    x, y, right, bottom = crop_rect(spec["region"])
    transform = [right - x, 0, 0, bottom - y, x, y]
    geometry = shape(spec["geometry"])
    if (geometry.geom_type not in ("Point", "LineString", "Polygon") or geometry.is_empty
            or get_coordinate_dimension(geometry) != 2 or not geometry.is_valid or not UNIT.covers(geometry)
            or (geometry.geom_type == "LineString" and (not geometry.is_simple or not geometry.length))
            or (geometry.geom_type == "Polygon" and not geometry.area)):
        raise ValueError("Expected a valid simple 2D feature in the declared unit frame")
    if spec["frame"] == "crop-uv":
        geometry = affine_transform(geometry, transform)
    elif spec["frame"] != "full-source-uv":
        raise ValueError("Expected frame full-source-uv or crop-uv")
    static = affine_transform(footprint(sheet.get("k")), transform)
    after_static = stage(geometry, static)
    if not recordings:
        recordings = {"unrecorded": {}}
    states, boundaries = {}, {}
    for name, recording in recordings.items():
        if "retained" not in recording:
            boundary = static if after_static["status"] == "completely excluded" else None
        elif recording["retained"] is None:
            boundary = static
        else:
            rect = recording["retained"]
            a, b, w, h = (rect[k] for k in ("x", "y", "w", "h"))
            if not (0 <= a < a+w <= 1+1e-12 and 0 <= b < b+h <= 1+1e-12):
                raise ValueError("Invalid recorded PBX rectangle")
            boundary = static.intersection(affine_transform(box(a, b, a+w, b+h), transform))
        boundaries[name] = boundary
        states[name] = {**recording, "result": stage(geometry, boundary)}
    comparisons = []
    for low in (0, 2, 4):
        for step in (0, 1):
            names = [f"{low}-{step}", f"{low+1}-{1-step}"]
            if not all(name in states for name in names):
                continue
            a, b = (states[name] for name in names)
            if any(a[k] != b[k] for k in ("zoom", "viewport", "dpr", "response")):
                continue
            low_boundary, high_boundary = (boundaries[name] for name in names)
            change = None
            if low_boundary is not None and high_boundary is not None:
                if geometry.geom_type == "Point":
                    change = a["result"]["included"] != b["result"]["included"]
                else:
                    low_kept = geometry.intersection(low_boundary)
                    high_kept = geometry.intersection(high_boundary)
                    changed = low_kept.symmetric_difference(high_kept)
                    change = (changed.area if geometry.geom_type == "Polygon" else changed.length) > 0
            comparisons.append({"low_high_states": names, "zoom": a["zoom"], "dpr": a["dpr"],
                                "clipping_changed": change, "low_high_results": [a["result"], b["result"]]})
    return {"feature": spec, "scope": "ordinary layer, nominal continuous clipping",
            "crop": stage(geometry, box(x, y, right, bottom)), "static": after_static,
            "pbx_states": states, "matched_starts": comparisons,
            "neighbor_preservation": "unknown"}


def recorded(key, archive, sheet, replay_sheet):
    if key not in (MAY, CLARK) or replay_sheet is None or any(
        sheet.get(field) != replay_sheet.get(field) for field in ("r", "k")
    ):
        return {}
    number = "73" if key == MAY else "63"
    states = archive.get("states", {})
    results = {}
    for name, state in states.items():
        entry = state["sheets"][number]
        first = states.get(name.split("-")[0] + "-0")
        if first is None:
            continue
        initial = first["sheets"][number]
        responses = []
        for load in (initial, entry):
            width = load.get("width")
            source = archive.get("sources", {}).get(f"{number}-{width}")
            if source and not source["url"].endswith(f":{key[:-1]}/full/{width},/0/default.jpg"):
                raise ValueError("Recorded response identity mismatch")
            responses.append(source["sha256"] if source else None)
        record = {"source": RECORD + "#/states/" + name + "/sheets/" + number,
                  "viewer_blob": REPLAY_VIEWER, "first_zoom": first["z"],
                  "zoom": state["z"], "viewport": [state["width"], state["height"]],
                  "dpr": state["dpr"], "first_dimensions": [initial.get("width"), initial.get("height")],
                  "dimensions": [entry.get("width"), entry.get("height")],
                  "first_response": responses[0], "response": responses[1]}
        if all(responses) and initial.get("loaded") and entry.get("loaded") and "retained" in entry:
            record["retained"] = entry["retained"]
        results[name] = record
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--examples", action="store_true")
    args.add_argument("--input", type=Path)
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()
    try:
        run("node", "scripts/check-1901.cjs")
        baseline = read_json("data/baseline-1901.json")["sheets"]
        sheets = {s["id"] + ":" + s.get("part", ""): s for s in baseline}
        try:
            archive = read_json(RECORD)
        except FileNotFoundError:
            archive = {}
        prior = run("git", "cat-file", "blob", REPLAY_VIEWER)
        replay = json.loads(re.search(r"const SHEETS=(.*?);", prior)[1])
        replay_sheets = {s["id"] + ":" + s.get("part", ""): s for s in replay}
        specs = examples()
        if options.input:
            with options.input.open("rb") as stream:
                raw = stream.read(65537)
            if len(raw) > 65536:
                raise ValueError("Feature input exceeds 64 KiB")
            specs = [json.loads(raw)]
        reports = []
        for spec in specs:
            key = spec["key"]
            sheet = sheets[key]
            reports.append(measure(spec, sheet, recorded(key, archive, sheet, replay_sheets.get(key))))
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, ShapelyError,
            subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    if options.json:
        print(json.dumps(reports, indent=2))
        return
    for report in reports:
        print(report["feature"]["feature"], "| static", report["static"]["status"])
        for pair in report["matched_starts"]:
            print(" ", "/".join(pair["low_high_states"]), "low/high start",
                  " → ".join(map(label, pair["low_high_results"])))
        if not report["matched_starts"]:
            for name, state in report["pbx_states"].items():
                print("  PBX", name, label(state["result"]))


def label(row):
    return (f"{row['fraction_retained']:.1%} retained" if "fraction_retained" in row else row["status"])


if __name__ == "__main__":
    main()
