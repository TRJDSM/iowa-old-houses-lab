"""Replay the bounded Sheet 67 comparisons using local metadata and frozen picks."""

from hashlib import sha256
from math import dist
import json
from pathlib import Path
import sys

from pyproj.enums import TransformDirection
from shapely import Point

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_coordinates import WEB, grid_xy, viewer_web
from lab_reference import References
from lab_seams import Endpoint, Seam, geometric_contact, measure_seam, observed_visibility

WAVE = "docs/runs/20261219T0244Z-university"
TRIAL = "data/controls/sheet67-pending-20261219.json"
FREEZE = "1081c60c0ae3263b24e7d67306a5d3d9238d94c96ca4e9c7ecdd5b07a87232ec"


def read(path):
    return json.loads(path.read_bytes())


def key(sheet, part=""):
    return f"g02629190101:02629_01_1901-{sheet:04d}:{part}"


def endpoint(sheet, x, y, *, centre):
    offset = 0.5 if centre else 0
    return Endpoint(key(sheet), "full", ((x + offset) / 2400, (y + offset) / 2817))


def shape_entry(sheet):
    return {"region": sheet.get("r", "full"), "anchors": sheet["a"], "mask_uv": sheet.get("k")}


def main():
    freeze = RUN / "freeze.json"
    assert sha256(freeze.read_bytes()).hexdigest() == FREEZE
    design = read(freeze)
    refs = References(ROOT)
    trial = read(ROOT / TRIAL)
    k49, k66, k67 = (key(sheet) for sheet in (49, 66, 67))
    shapes = {k: shape_entry(s) for k, s in refs.sheets.items()}
    current = {k: (s["region"], s["anchors"]) for k, s in shapes.items()}
    assert trial["key"] == k67 and current[k67][1] == trial["anchorBefore"]
    assert refs.entries[k49]["status"] == "approved"
    assert refs.entries[k66]["status"] == "retained_original"
    withdrawn = {**current, k67: ("full", trial["anchorAfter"])}

    def compare(a, b):
        seam = Seam(a, b)
        order = (a.key, b.key)
        return {
            "endpoints": [{"key": e.key, "uv": e.uv, **observed_visibility(e, shapes[e.key])}
                          for e in (a, b)],
            "current": measure_seam(seam, current, order),
            "withdrawn_67": measure_seam(seam, withdrawn, order),
        }

    joint = read(ROOT / WAVE / "joint.json")
    university = {}
    for feature, (x67, y67, x49, y49) in joint["pairs67to49"].items():
        university[feature] = compare(endpoint(67, x67, y67, centre=False),
                                      endpoint(49, x49, y49, centre=False))

    eighth = {}
    picks = {}
    for feature, group, side, x66, y66, x67, y67 in design["eighth_street_corners"]:
        on66, on67 = (endpoint(66, x66, y66, centre=True), endpoint(67, x67, y67, centre=True))
        eighth[feature] = {"group": group, **compare(on66, on67)}
        picks[feature] = (on66, on67)
    opposite = {}
    for group in ("Indiana", "North"):
        for edge in ("N", "S"):
            west, east = picks[f"{group} {edge}W"], picks[f"{group} {edge}E"]
            name = f"{group} {edge}"
            result = compare(west[0], east[1])
            result["same_sheet_right_of_way_width"] = {}
            for sheet, w, e in zip((66, 67), west, east, strict=True):
                a, b = (grid_xy(viewer_web(current[key(sheet)][1], p.uv)) for p in (w, e))
                result["same_sheet_right_of_way_width"][str(sheet)] = dist(a, b) / 0.3048
            opposite[name] = result

    contact = {}
    for part in ("a", "c"):
        k65 = key(65, part)
        assert refs.entries[k65]["status"] == "approved"
        revised = {**refs.sheets[k65], **refs.variants[k65]["revised_1901"]}
        contact[k65] = {name: {k: geometric_contact(shapes[k], s) for k in (k66, k67)}
                        for name, s in (("ordinary", shapes[k65]), ("revised", shape_entry(revised)))}

    def reference_at(pick):
        web = viewer_web(current[pick.key][1], pick.uv)
        return {
            "lon_lat": WEB.transform(*web, direction=TransformDirection.INVERSE),
            "regions": {year: index.point(Point(web)) for year, index in refs.editions.items()},
        }

    landmarks = {
        "University shed": endpoint(67, 352, 2643, centre=False),
        "University alley W": endpoint(67, 451, 2618, centre=False),
        "8th Indiana NE": picks["Indiana NE"][1],
        "8th North NE": picks["North NE"][1],
        "5th Indiana": endpoint(67, 2203, 515, centre=False),
        "5th North frontage": endpoint(67, 2205, 1354, centre=False),
    }
    evidence = {
        "freeze_sha256": FREEZE,
        "input_sha256": refs.inputs.hashes,
        "archived_evidence_sha256": {
            path: sha256((ROOT / path).read_bytes()).hexdigest()
            for path in (TRIAL, f"{WAVE}/joint.json", design["source_digests"])
        },
        "anchor_sets": {name: {k: dict(region=s[k][0], anchors=s[k][1]) for k in (k49, k66, k67)}
                        for name, s in (("current", current), ("withdrawn_67", withdrawn))},
        "older_parcel_comparison_ft": {k: trial[k] for k in ("original", "trial")},
        "university_49_minus_67": university,
        "eighth_street_same_side_67_minus_66": eighth,
        "eighth_street_opposite_side_67_minus_66": opposite,
        "sheet_65_geometric_contact": contact,
        "witness_reference_masks": {name: reference_at(p) for name, p in landmarks.items()},
        "1957_ordinary_67": refs.placement(k67)["ordinary"]["editions"]["1957"],
    }
    print(json.dumps(evidence, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
