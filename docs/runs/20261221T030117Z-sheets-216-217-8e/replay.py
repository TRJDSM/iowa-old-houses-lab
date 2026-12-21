"""Replay frozen Phase 8E evidence with the lab's viewer and seam geometry."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from pyproj.enums import TransformDirection

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from lab_alignment import error_metrics, median_translation
from lab_coordinates import GRID, WEB, grid_xy, pixel_center, viewer_web
from lab_reference import viewer_inputs
from lab_seams import Endpoint, Seam, measure_seam, observed_visibility

FREEZE = "c1fe242a0167fa8e198ed79dad9b6b05893dcc497ebb4807c12d027ff45dd518"
PREVIOUS = ROOT / "data/controls/20261221T021337Z-sheets-214-215-8d.json"


def read(path):
    return json.loads(path.read_bytes())


def main():
    manifest = ROOT / "data/controls" / f"{RUN.name}.json"
    assert sha256(manifest.read_bytes()).hexdigest() == FREEZE
    design = read(manifest)
    assert sha256((RUN / "design.json").read_bytes()).hexdigest() == design["design_sha256"]
    assert sha256(PREVIOUS.read_bytes()).hexdigest() == design["phase8d_controls_sha256"]
    earlier = read(PREVIOUS)["sources"]
    sources = {"215": earlier["215"], **design["sources"]}
    _, all_sheets, _, _ = viewer_inputs((ROOT / "review.html").read_text(),
                                      read(ROOT / "data/placement-tracker.json"),
                                      read(ROOT / "data/approved-anchors.json"))
    sheets = {n: all_sheets[s["key"]] for n, s in sources.items()}
    current = {n: s["a"] for n, s in sheets.items()}

    def endpoint(n, xy):
        return Endpoint(sources[n]["key"], "full", tuple(pixel_center(xy, sources[n]["size"]).tolist()))

    def to_grid(n, xy, anchors):
        return grid_xy(viewer_web(anchors[n], endpoint(n, xy).uv))

    def target(ll):
        return grid_xy(np.array(WEB.transform(*ll)))

    def raw_pick(n, label):
        return sources[n]["picks"][label]["refined"]

    # Equal influence per opening and no contribution from any seam or check.
    groups = {}
    for row in design["fit"]:
        groups.setdefault(row["group"], []).append(
            target(row["lonlat"]) - to_grid("216", raw_pick("216", row["pick"]), current))
    means = {name: np.mean(values, axis=0).tolist() for name, values in groups.items()}
    shift = median_translation(((0, 0), value) for value in means.values())
    grid_anchors = grid_xy(viewer_web(current["216"], [(0, 0), (1, 0), (0, 1)])) + shift
    lon, lat = WEB.transform(*GRID.transform(*grid_anchors.T, direction=TransformDirection.INVERSE),
                             direction=TransformDirection.INVERSE)
    translated = {**current, "216": np.stack((lat, lon), axis=-1).tolist()}
    states = {"original": current, "translated_216": translated}

    def corner_scores(obs):
        rows = []
        for row in obs:
            expected = target(row["lonlat"])
            result = {"pick": row["pick"], "group": row["group"]}
            for name, anchors in states.items():
                delta = expected - to_grid("216", raw_pick("216", row["pick"]), anchors)
                result[name] = {"target_minus_scan_en_m": delta.tolist(), "radial_m": float(np.linalg.norm(delta))}
            rows.append(result)
        return {"points": rows, "metrics_m": {name: error_metrics([r[name]["radial_m"] for r in rows])
                                                for name in states}}

    def visibility(n, e):
        return observed_visibility(e, {"region": sheets[n].get("r", "full"), "mask_uv": sheets[n].get("k")})

    def compare(n, pixel, m, other, direction=None, order=None):
        a, b = endpoint(n, pixel), endpoint(m, other)
        line = endpoint(n, direction) if direction else None
        seam = Seam(b, a, line.uv if line else None)
        out = {"visibility": {n: visibility(n, a), m: visibility(m, b)}}
        for name, anchors in states.items():
            geo = {sources[k]["key"]: ("full", anchors[k]) for k in (n, m)}
            out[name] = measure_seam(seam, geo, order or (a.key, b.key))
        return out

    def normal(a, b):
        vector = b-a
        return np.array([-vector[1], vector[0]]) / np.linalg.norm(vector)

    perimeter = {}
    for label, row in design["eastern_perimeter_normals"].items():
        a, b = map(target, row["line_lonlat"])
        perimeter[label] = {name: float(normal(a, b) @ (to_grid("216", row["scan_px"], anchors)-a))
                            for name, anchors in states.items()}

    west = {label: compare("215", pair[1], "216", earlier["216"]["lines"][label][1], pair[0])
            for label, pair in earlier["215"]["lines"].items()}
    eastern = {label: compare("216", raw_pick("216", label), "217", raw_pick("217", label))
               for label in design["seam_216_217"]}
    fair = {label: compare("217", pair["217"][0], "218", pair["218"][0], pair["217"][1])
            for label, pair in design["seam_217_218"].items()}

    def ring_points(n):
        return np.array([to_grid(n, p, current) for p in design["cattle_exhibit"][n]])

    # Describe 217's short visible arc relative to the longer fixed 218 arc.
    east_arc = ring_points("218")
    origin = east_arc.mean(axis=0)
    centered = east_arc-origin
    radius_eq = np.sum(centered**2, axis=1)
    fit, _, rank, _ = np.linalg.lstsq(np.column_stack((2*centered, np.ones(len(centered)))), radius_eq, rcond=None)
    assert rank == 3
    center = origin+fit[:2]
    radius = float(np.sqrt(fit[2]+fit[:2] @ fit[:2]))
    ring = {"center_218_grid_m": center.tolist(), "radius_218_m": radius}
    for n in ("217","218"):
        arc = ring_points(n)-center
        ring[n] = {"radial_offsets_m": (np.linalg.norm(arc, axis=1)-radius).tolist(),
                   "mask_contains": [visibility(n, endpoint(n, p))["inside_ordinary_static_mask"]
                                     for p in design["cattle_exhibit"][n]]}
    print(json.dumps({
        "controls_sha256": FREEZE, "original_anchors": current,
        "diagnostic_216_anchors": translated["216"], "translation_east_north_m": shift,
        "single_opening_shift_m": means, "fit_216": corner_scores(design["fit"]),
        "held_dean_216": corner_scores(design["validation"]), "held_eastern_216_normals_m": perimeter,
        "fixed_215_outward": west, "same_side_216_217": eastern,
        "fixed_218_logan_outward": fair, "cattle_exhibit_relative_ring": ring,
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
