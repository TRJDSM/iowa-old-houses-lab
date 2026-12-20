"""Rescore the frozen Phase 8A diagnostics. Run from the lab root."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(Path("scripts").resolve()))
from feature_clip import measure as measure_clipping
from lab_candidate import compare_measurement, summarize
from lab_coordinates import ReferenceRaster, WEB, grid_xy, viewer_web
from lab_geographic import distances
from lab_seams import Endpoint, Seam, measure_seam
from lab_transform import fit_proper_transform

HERE = Path(__file__).resolve().parent
PREFIX = "g02629190102:02629_02_1901-0"
SIZE = np.array([1041, 1230])
MODELS = ("original", "translation", "rigid", "similarity")
FROZEN = "0a531c6566510842ff3606bea1d32acf51a7ef62738e32b8ffed38f6137af798"


def key(number):
    return PREFIX + number + ":"


def uv(point):
    return np.asarray(point) / SIZE


def grid(anchors, point):
    return grid_xy(viewer_web(anchors, uv(point)))


def point_error(source, target):
    delta = target - source
    return {"metric": "point", "east": distances(float(delta[0])),
            "north": distances(float(delta[1])),
            "distance": distances(float(np.linalg.norm(delta)))}


def point_distance(first, second):
    return distances(float(np.linalg.norm(second - first)))


def summarize_states(rows, field):
    names = tuple(rows[0][field])
    return {
        name: summarize({r["feature"]: r[field][name] for r in rows},
                        {r["feature"]: r[field][names[0]] for r in rows})["point"]
        for name in names
    }


def seam_checks(picks, sheets, models):
    rows = []
    for label, left, left_px, right, right_px in picks:
        pair = key(left), key(right)
        seam = Seam(Endpoint(pair[0], "full", uv(left_px).tolist()),
                    Endpoint(pair[1], "full", uv(right_px).tolist()))
        results = {}
        for name in MODELS if right == "176" else ("original",):
            geometry = {k: (sheets[k]["r"], sheets[k]["a"]) for k in pair}
            if right == "176":
                geometry[key(right)] = ("full", models[name])
            results[name] = measure_seam(seam, geometry, pair)
        rows.append({"feature": label, "pair": [left, right], "results": results,
                     "changes": {n: compare_measurement(v, results["original"])
                                 for n, v in results.items()}})
    return {
        "measurements": rows,
        "by_pair": {
            "-".join(pair): summarize_states([r for r in rows if tuple(r["pair"]) == pair], "results")
            for pair in sorted({tuple(r["pair"]) for r in rows})
        }
    }


def photo_checks(study, sheets, models, metadata):
    output = {}
    for number, observations in study["aerial_centers"].items():
        anchors = sheets[key(number)]["a"]
        states = models if number == "176" else {"original": anchors}
        rows = []
        for feature, scan, early, late in observations:
            first, second = (grid(anchors, p) for p in (early, late))
            rows.append({
                "feature": feature,
                "reference_pixels_outer_edge": {
                    year: raster.from_web(viewer_web(anchors, uv(points)),
                                          convention="outer-edge").tolist()
                    for (year, raster), points in zip(metadata.items(), (early, late))
                },
                "1950_minus_1930": point_error(first, second),
                "1930": {n: point_error(grid(a, scan), first) for n, a in states.items()},
                "1950": {n: point_error(grid(a, scan), second) for n, a in states.items()}
            })
        spans = []
        for i, j in study["span_pairs"][number]:
            length = {
                label: point_distance(grid(anchors, p), grid(anchors, q))
                for label, p, q in zip(("original", "1930", "1950"),
                                       observations[i][1:], observations[j][1:])
            }
            length.update({
                name: point_distance(grid(a, observations[i][1]), grid(a, observations[j][1]))
                for name, a in states.items() if name != "original"
            })
            spans.append({"ends": [observations[i][0], observations[j][0]], "length": length})
        output[number] = {
            "measurement_scope": "Sanborn ROW midpoints against coarse aerial apparent travel axes",
            "measurements": rows,
            "summary": {year: summarize_states(rows, year) for year in metadata},
            "reference_difference": summarize({r["feature"]: r["1950_minus_1930"] for r in rows})["point"],
            "spans": spans
        }
    return output


def cross(first, second):
    return first[0] * second[1] - first[1] * second[0]


def shaw_checks(study, models, original_row):
    positions = {n: grid_xy(WEB.transform(*p, errcheck=True))
                 for n, p in study["shaw_parcel_rivals"].items()}
    corner, next_lot, chamfer, upper, lower = positions.values()
    frontage, west_edge = next_lot - corner, lower - upper
    projection = corner + frontage * cross(lower - corner, west_edge) / cross(frontage, west_edge)
    rivals = {"saved_corner": corner, "one_boundary_west": next_lot,
              "other_chamfer_end": chamfer, "west_ROW_extended_across_Shaw": projection}
    return {
        label: {"offset_from_saved_vertex": point_error(corner, target),
                "measurements": {n: point_error(grid_xy(viewer_web(a, original_row["uv"])), target)
                                 for n, a in models.items()}}
        for label, target in rivals.items()
    }


def parcel_center_comparison(rows, photo_picks, anchors):
    output = {}
    for street in ("Scott", "Shaw"):
        name = f"SE 12th / {street}"
        corners = [r for r in rows if r["feature"].rsplit(" ", 1)[0] == name]
        assert len(corners) == 4
        center = np.mean([grid_xy(WEB.transform(*r["lon_lat"])) for r in corners], axis=0)
        _, _, early, late = next(r for r in photo_picks if r[0] == name)
        output[name] = {year: point_error(center, grid(anchors, position))
                        for year, position in (("1930", early), ("1950", late))}
    return output


def deletion_checks(rows, anchors):
    fit = [r for r in rows if r["role"] == "fit"]
    output = {}
    for remove, keep in {
        "none": lambda r: True, "Scott": lambda r: "Scott" not in r["feature"],
        "Maury": lambda r: "Maury" not in r["feature"],
        "OID_1779258": lambda r: r["parcel"] != 1779258
    }.items():
        group = [r for r in fit if keep(r)]
        source = [grid_xy(viewer_web(anchors, r["uv"])) for r in group]
        target = [grid_xy(WEB.transform(*r["lon_lat"])) for r in group]
        result = {"n_fit": len(group),
                  "centered_source_singular_values_m": np.linalg.svd(
                      np.asarray(source) - np.mean(source, axis=0), compute_uv=False).tolist()}
        try:
            t = fit_proper_transform(source, target, uniform_scale=True)
            result.update(scale=t.scale, rotation_deg=float(np.degrees(t.angle)))
        except ValueError as error:
            result["degenerate"] = str(error)
        output[remove] = result
    return output


def main():
    assert sha256((HERE / "freeze.json").read_bytes()).hexdigest() == FROZEN
    study = json.loads((HERE / "picks.json").read_text())
    viewer = Path("review.html").read_text()
    sheets = {s["id"] + ":" + s.get("part", ""): s
              for s in json.loads(re.search(r"const SHEETS=(.*?);", viewer)[1])}
    joint = json.loads(subprocess.check_output(
        [sys.executable, "-B", "scripts/pipeline.py", "joint", key("175"), key("176"), "--json"]))
    assert joint["ok"]
    place = joint["placements"][key("176")]
    models = {n: place["states"][n]["anchors"] for n in MODELS}
    assert models["original"] == sheets[key("176")]["a"]
    archive = json.loads(Path(place["archived_control_report"]).read_text())
    rasters = {year: ReferenceRaster.from_returned_extent(
        (aerial["width"], aerial["height"]), aerial["extent"])
        for year in ("1930", "1950") for aerial in (archive["sources"]["se"]["aerials"][year],)
        if aerial["sha256"] == study["sources"][year]["image_sha256"]}
    assert len(rasters) == 2

    dimensions = {}
    for n, spans in study["printed_spans"].items():
        states = models if n == "176" else {"original": sheets[key(n)]["a"]}
        dimensions[n] = [
            {"feature": label, "printed": distances(ft * 0.3048),
             "mapped": {model: point_distance(grid(a, p), grid(a, q)) for model, a in states.items()}}
            for label, p, q, ft in spans
        ]

    clipping = []
    for number, label, (x, y, right, bottom) in study["ink_box_proxies"]:
        ring = [uv(p).tolist() for p in [(x, y), (right, y), (right, bottom), (x, bottom), (x, y)]]
        spec = {"key": key(number), "region": "full", "frame": "crop-uv", "feature": label,
                "geometry": {"type": "Polygon", "coordinates": [ring]},
                "provenance": "Original JP2 in freeze.json, bounding box on unrotated preview",
                "uncertainty": "Ink witness box, not a footprint or a complete structure inventory"}
        # The maximum inset is a sensitivity geometry, not a measured first-load PBX.
        recordings = {"unrecorded": {}, "maximum_inset_sensitivity": {
            "retained": {"x": .06, "y": .06, "w": .88, "h": .88}}}
        clipping.append(measure_clipping(spec, sheets[key(number)], recordings))

    controls = place["absolute"]["measurements"]
    shaw_sw, = (r for r in controls if r["feature"] == "SE 13th / Shaw SW")
    results = {
        "archived": {
            "geography": place["absolute"],
            "relative": [{k: c[k] for k in ("states", "internal", "outward", "seam_regressions")}
                         for c in joint["combinations"]],
            "unsupported_contacts": joint["unsupported_contacts"]
        },
        "refined_relative": seam_checks(study["seam"], sheets, models),
        "aerial_preview": photo_checks(study, sheets, models, rasters),
        "printed_dimensions": dimensions,
        "parcel_center_vs_photo": parcel_center_comparison(
            controls, study["aerial_centers"]["176"], models["original"]),
        "shaw_vertex_sensitivity": shaw_checks(study, models, shaw_sw),
        "fit_geometry_deletions": deletion_checks(controls, models["original"]),
        "feature_clipping": clipping,
        "unresolved": ["independently bounded geographic registration",
                       "current and historical parcel corner continuity at the eastern diagonal",
                       "fresh evaluation groups", "rendered coverage"]
    }
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
