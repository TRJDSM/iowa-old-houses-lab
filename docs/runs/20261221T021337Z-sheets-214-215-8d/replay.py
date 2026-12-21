"""Replay fixed Phase 8D observations using the existing offline geometry tools."""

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
from lab_coordinates import GRID, WEB, ReferenceRaster, grid_xy, pixel_center, viewer_web
from lab_reference import viewer_inputs
from lab_seams import Endpoint, Seam, measure_seam, observed_visibility

FREEZE_SHA = "a7a23f60fb846c0cde8264435842cf3930839267c5354c0e053f39aa78897c72"
FRAME = ((0, 0), (1, 0), (0, 1))


def read(path):
    return json.loads(path.read_bytes())


def encode(anchors, shift):
    shifted = grid_xy(viewer_web(anchors, FRAME)) + shift
    x, y = GRID.transform(*shifted.T, direction=TransformDirection.INVERSE)
    lon, lat = WEB.transform(x, y, direction=TransformDirection.INVERSE)
    return np.stack((lat, lon), axis=-1).tolist()


def main():
    manifest = ROOT / "data/controls" / f"{RUN.name}.json"
    assert sha256(manifest.read_bytes()).hexdigest() == FREEZE_SHA
    frozen = read(manifest)
    assert sha256((RUN / "design.json").read_bytes()).hexdigest() == frozen["design_sha256"]
    _, sheets, _, _ = viewer_inputs((ROOT / "review.html").read_text(),
                                    read(ROOT / "data/placement-tracker.json"),
                                    read(ROOT / "data/approved-anchors.json"))
    observations = frozen["absolute_parcel_corners"]
    source = frozen["sources"]
    shapes = {n: sheets[s["key"]] for n, s in source.items()}
    baseline = {n: shape["a"] for n, shape in shapes.items()}
    for shape in shapes.values():
        assert shape.get("r", "full") == "full" and not shape.get("k")

    def uv(n, xy):
        return pixel_center(xy, source[n]["size"])

    def pos(n, xy, anchors):
        return grid_xy(viewer_web(anchors[n], uv(n, xy)))

    def point(n, label, anchors):
        return pos(n, source[n]["picks"][label]["refined"], anchors)

    def target(ll):
        return grid_xy(np.asarray(WEB.transform(*ll)))

    # Give each physically connected opening equal influence.
    shifted = baseline.copy()
    parameters = {}
    for n, roles in observations.items():
        grouped = {}
        for row in roles["fit"]:
            delta = target(row["lonlat"]) - point(n, row["pick"], baseline)
            grouped.setdefault(row["group"], []).append(delta)
        means = {group: np.mean(vectors, axis=0) for group, vectors in grouped.items()}
        shift = median_translation(((0, 0), value.tolist()) for value in means.values())
        shifted[n] = encode(baseline[n], shift)
        parameters[n] = {"shift_en_m": shift, "single_group_en_m": {k: v.tolist() for k, v in means.items()}}

    def score(n, rows):
        values = []
        for row in rows:
            truth = target(row["lonlat"])
            item = {"pick": row["pick"], "group": row["group"]}
            for name, anchors in (("baseline", baseline), ("translation", shifted)):
                en = truth - point(n, row["pick"], anchors)
                item[name] = {"ref_minus_scan_en_m": en.tolist(), "radial_m": float(np.linalg.norm(en))}
            values.append(item)
        summary = {name: error_metrics([r[name]["radial_m"] for r in values])
                   for name in ("baseline", "translation")}
        return {"metrics_m": summary, "points": values}

    def line_error(a, b, p):
        vec = b-a
        unit = vec / np.linalg.norm(vec)
        return {"normal_m": float(np.array([-unit[1], unit[0]]) @ (p-a)),
                "along_m": float(unit @ (p-a))}

    def endpoint(n, xy):
        return Endpoint(source[n]["key"], "full", tuple(uv(n, xy).tolist()))

    def seam_observation(n1, xy1, line, n2, xy2):
        a, b = endpoint(n1, xy1), endpoint(n2, xy2)
        second = tuple(uv(n1, line).tolist())
        tie = Seam(b, a, second)
        visibility = {
            n: observed_visibility(e, {"region": "full", "mask_uv": shapes[n].get("k")})
            for n, e in ((n1, a), (n2, b))
        }
        output = {"visibility": visibility}
        for name, anchors in (("baseline", baseline), ("translation", shifted)):
            geo = {source[n]["key"]: ("full", anchors[n]) for n in (n1, n2)}
            output[name] = measure_seam(tie, geo, (a.key, b.key))
            output[name]["along_m"] = line_error(pos(n1, xy1, anchors), pos(n1, line, anchors),
                                                   pos(n2, xy2, anchors))["along_m"]
        return output

    center = {}
    for year, row in frozen["aerial"].items():
        ras = ReferenceRaster.from_returned_extent((row["width"], row["height"]), row["extent"])
        center[year] = {name: ras.to_grid(p, convention="center-index") for name, p in row["samples"].items()}

    internal = {}
    for label, line in source["214"]["lines"].items():
        row = source["214"]["picks"][label]["refined"]
        other = label.replace("NW", "NE").replace("SW", "SE")
        internal[label] = seam_observation("214", row, line[1], "215", source["215"]["picks"][other]["refined"])
    exterior = {}
    for label, pair in source["215"]["lines"].items():
        other = source["216"]["lines"][label][1]
        exterior[label] = seam_observation("215", pair[1], pair[0], "216", other)

    perimeter = {}
    for row in frozen["sheet_215_east_perimeter_lines"]:
        label = row["pick"]
        a, b = map(target, row["line_lonlat"])
        xy = source["215"]["lines"][label][0]
        perimeter[label] = {name: line_error(a, b, pos("215", xy, anchors))["normal_m"]
                            for name, anchors in (("baseline", baseline), ("translation", shifted))}

    print(json.dumps({
        "controls_sha256": FREEZE_SHA,
        "original_anchors": baseline,
        "diagnostic_translation_anchors": shifted,
        "translations": parameters,
        "parcel_checks": {n: {role: score(n, v) for role, v in groups.items()}
                          for n, groups in observations.items()},
        "aerial_2023_2025_minus_1930_en_m_center_proxies": {
            name: (center["2023_2025_nc"][name] - pos1930).tolist()
            for name, pos1930 in center["1930"].items()},
        "e27_cross_street_frontage_continuation": internal,
        "eastern_outward_frontages_216_minus_215": exterior,
        "east_215_scan_minus_parcel_frontage_normals_m": perimeter,
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
