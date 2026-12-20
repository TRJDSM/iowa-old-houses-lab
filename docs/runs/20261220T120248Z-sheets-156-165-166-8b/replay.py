"""Replay Phase 8B from the lab root using the existing coordinate engines."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
from pyproj.enums import TransformDirection
from shapely import Point, box

sys.path.insert(0, str(Path("scripts").resolve()))
from lab_clipping import footprint
from lab_coordinates import GRID, WEB, ReferenceRaster, grid_xy, viewer_web
from lab_seams import Endpoint, Seam, measure_seam
from lab_transform import fit_least_squares_translation

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(Path(path).read_text())


def key(number):
    return f"g02629190102:02629_02_1901-{number:04d}:"


def magnitudes(source, target):
    delta = target - source
    return [*delta.tolist(), float(np.linalg.norm(delta))]


def lonlat_grid(points):
    return grid_xy(np.stack(WEB.transform(*np.asarray(points).T), axis=-1))


def summary(rows):
    array = np.asarray(rows)
    return {
        "count": len(array),
        "rmse": float(np.sqrt(np.mean(array[:, 2] ** 2))),
        "median": float(np.median(array[:, 2])),
        "max": float(array[:, 2].max()),
        "bias_en": array[:, :2].mean(axis=0).tolist()
    }


def main():
    picks = read(Path("data/controls") / f"{HERE.name}.json")
    assert hashlib.sha256((HERE / "freeze.json").read_bytes()).hexdigest() == picks["freeze_sha256"]
    archive_path = Path("data/controls/east-screen-01.json")
    freeze = read(HERE / "freeze.json")
    assert hashlib.sha256(archive_path.read_bytes()).hexdigest() == freeze["source_sha256"]["east-screen-01"]
    report = read(archive_path)
    saved = next(e for e in report["entries"] if e["key"] == key(165))
    sheet_entries = json.loads(re.search(r"const SHEETS=(.*?);", Path("review.html").read_text())[1])
    sheets = {s["id"] + ":" + s.get("part", ""): s for s in sheet_entries}
    entries = {e["key"]: e for e in read("data/placement-tracker.json")["entries"]}
    original = {k: (sheets[k]["r"], e["currentAnchors"]) for k, e in entries.items()}
    for number in (155, 156, 164, 165, 166, 167):
        k = key(number)
        assert sheets[k]["a"] == entries[k]["currentAnchors"]
    size = np.array(picks["scan_preview_pixels"])

    def grid(assets, sheet, px):
        return grid_xy(viewer_web(assets[key(sheet)][1], np.asarray(px) / size))

    aerial = report["sources"]["east"]["aerials"]
    refs = {
        year: ReferenceRaster.from_returned_extent(
            (aerial[year]["width"], aerial[year]["height"]), aerial[year]["extent"])
        for year in ("1930", "1950")
    }

    def ref_grid(ref, pixel):
        return ref.to_grid(pixel, convention=picks["aerial_convention"],
                           crop_origin=picks["aerial_crop_origin_parent_pixels"])

    references = {label: [ref_grid(refs["1930"], early), ref_grid(refs["1950"], late)]
                  for label, _, _, early, late in picks["aerial_centers"]}
    reference_only = {label: magnitudes(*values) for label, values in references.items()}
    parcel_by_feature = {row["feature"]: row["lonLat"] for row in saved["observations"]}
    west_court = lonlat_grid(parcel_by_feature["E 13th / Court NW"])
    west_walnut = lonlat_grid(parcel_by_feature["E 13th / Walnut SW"])
    parcel_along = west_walnut - west_court
    unit = parcel_along / np.linalg.norm(parcel_along)
    east_normal = np.array([unit[1], -unit[0]])

    def bearing(vector):
        return float(np.degrees(np.arctan2(*vector)))

    right_of_way = {
        "2017_west_frontage_bearing_deg_from_grid_north": bearing(parcel_along),
        "2017_corner_to_corner_span_m": float(np.linalg.norm(parcel_along)),
        "photo_axis_proxies": {}
    }
    for index, epoch in enumerate(refs):
        walnut = references["Walnut E 13th"][index]
        court_center = references["Court E 13th"][index]
        right_of_way["photo_axis_proxies"][epoch] = {
            "bearing_deg_from_grid_north": bearing(walnut - court_center),
            "center_to_center_span_m": float(np.linalg.norm(walnut - court_center)),
            "court_center_east_of_west_frontage_line_m": float((court_center - west_court) @ east_normal),
            "walnut_center_east_of_west_frontage_line_m": float((walnut - west_walnut) @ east_normal)
        }

    court = next(row for row in picks["aerial_centers"] if row[1] == "court-13")
    translation = fit_least_squares_translation(
        [grid(original, *court[2][0])], [np.mean(references[court[0]], axis=0)])
    anchors = grid(original, 165, [[0, 0], [size[0], 0], [0, size[1]]])
    web = GRID.transform(*translation.apply(anchors).T, direction=TransformDirection.INVERSE)
    xy = WEB.transform(*web, direction=TransformDirection.INVERSE)
    court_anchors = np.stack(xy[::-1], axis=-1).tolist()
    models = {"unchanged": original}
    for name, a in (("parcel_translation", saved["models"]["translation"]["anchors"]),
                    ("parcel_rigid", saved["models"]["rigid"]["anchors"]),
                    ("court_translation", court_anchors)):
        models[name] = original | {key(165): ("full", a)}

    def is_visible(number, px):
        return footprint(sheets[key(number)].get("k")).covers(Point(np.asarray(px) / size))

    seams = []
    for label, group, left, lp, right, rp in picks["seams"]:
        pair = key(left), key(right)
        tie = Seam(Endpoint(pair[0], "full", (np.asarray(lp) / size).tolist()),
                   Endpoint(pair[1], "full", (np.asarray(rp) / size).tolist()))
        metrics = {name: measure_seam(tie, geometry, pair) for name, geometry in models.items()}
        seams.append({"label": label, "group": group, "pair": [left, right],
                      "static_visible": [is_visible(left, lp), is_visible(right, rp)],
                      "meters": {name: [m[c]["m"] for c in ("east", "north", "distance")]
                                 for name, m in metrics.items()}})
    air = []
    for label, group, sources, _, _ in picks["aerial_centers"]:
        for number, px in sources:
            for epoch, target in zip(refs, references[label]):
                air.append({"label": label, "group": group, "sheet": number, "epoch": epoch,
                            "meters": {name: magnitudes(grid(geometry, number, px), target)
                                       for name, geometry in models.items()}})
    parcel_checks = []
    for row in saved["observations"]:
        target = lonlat_grid(row["lonLat"])
        parcel_checks.append({
            "label": row["feature"], "oid": row["parcelOID"], "archived_role": row["role"],
            "meters": {name: magnitudes(grid(geometry, 165, np.array(row["uv"]) * size), target)
                       for name, geometry in models.items()}
        })
    widths = []
    for sheet, nw, sw, ne, se in picks["within_sheet_court_opening"]:
        widths.append([sheet, magnitudes(grid(original, sheet, nw), grid(original, sheet, sw)),
                       magnitudes(grid(original, sheet, ne), grid(original, sheet, se))])
    boxes = []
    for number, label, bounds in picks["static_ink_witness_boxes"]:
        x0, y0, x1, y1 = np.array(bounds) / np.tile(size, 2)
        mark = box(x0, y0, x1, y1)
        mask = footprint(sheets[key(number)].get("k"))
        boxes.append([number, label, mask.intersection(mark).area / mark.area,
                      mask.intersection(box(.06, .06, .94, .94)).intersection(mark).area / mark.area])
    print(json.dumps({
        "units_and_order": ["grid east m", "grid north m", "radial m"],
        "reference_only_1950_minus_1930": reference_only,
        "right_of_way_reference_comparison": right_of_way,
        "court_translation_pivot_shift_en": translation.target_pivot,
        "seams": seams, "aerials": air, "archived_parcel_checks": parcel_checks,
        "archived_parcel_holdout_summary": {
            name: summary([r["meters"][name] for r in parcel_checks if r["archived_role"] == "holdout"])
            for name in models
        },
        "court_opening_west_and_east": widths,
        "static_ink_ordinary_fraction_and_inset_probe": boxes
    }, indent=2))


if __name__ == "__main__":
    main()
