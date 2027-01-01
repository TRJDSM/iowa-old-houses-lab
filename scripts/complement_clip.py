"""Evaluate experimental neighboring masks offline. JSON outputs are proposals only."""

import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from pyproj import Proj
from shapely import transform
from shapely.errors import ShapelyError
from shapely.geometry import Point, box, mapping
from shapely.ops import unary_union

from lab_clipping import COMPOSITION, MARGINS, SOURCE, UNIVERSITY, footprint
from lab_complement import Plane, area, describe_mask, partition, proposal, report, route_line
from lab_coordinates import grid_xy, xy_array
from pipeline import read_json, run

WAVE = "docs/runs/20261219T0244Z-university/"
LINKED = "docs/runs/linked-originals/"
KEY49, KEY67, KEY47, KEY65 = (SOURCE + f"{n:04}:" for n in (49, 67, 47, 65))


def views(keys):
    run("node", "scripts/check-1901.cjs")
    baseline = read_json("data/baseline-1901.json")["sheets"]
    entries = read_json("data/placement-tracker.json")["entries"]
    return {entry["key"]: Plane(entry["key"], sheet.get("r", "full"), entry["currentAnchors"], sheet.get("k"))
            for entry, sheet in zip(entries, baseline) if entry["key"] in keys}


def probe(plane, owner, pixels, size, provenance):
    return {"key": plane.key, "owner": owner, "frame": "crop-uv", "region": plane.region,
            "id": f"Archived witness {pixels[0]},{pixels[1]}", "provenance": provenance,
            "uncertainty": "Working-image point proxy. Outline, stroke extent and replacement unknown.",
            "geometry": {"type": "Point", "coordinates": (np.array(pixels) / size).tolist()}}


def legacy_feet2(geometry):
    # Replay the historical local scale correction on exterior-vertex chords.
    scale = Proj(26915).get_factors(-93.636, 41.606).meridional_scale
    return transform(geometry, grid_xy).area / (.3048 * scale)**2


def replay49(live):
    archive_path = UNIVERSITY + "refined-seam.json"
    saved = read_json(archive_path)
    scale_source = read_json(WAVE + "sources.json")
    sizes = {key: np.array(scale_source[key]["work"]) for key in ("67", "49")}
    archived_models = read_json(WAVE + "models.json")
    north = read_json(UNIVERSITY + "north.json")
    anchors = {"67": archived_models["67"]["axis"]["anchors"], "49": north["similarity"]["anchors"]}
    # 49 moved in January 2027. This old trial used its first approved position, kept in the approval history.
    approved49 = next(a for a in read_json("data/controls/reopened-approvals-20261231.json")["approvals"]
                      if a["key"] == KEY49)
    if (north["approved"]["anchors"] != approved49["anchors"] or
            anchors["67"] != read_json("data/controls/sheet67-pending-20261219.json")["anchorAfter"]):
        raise ValueError("49/67 archived anchor cross-check failed")
    planes = {name: Plane(key, "full", anchors[name],
                          list(box(*(np.array(bounds) / np.tile(sizes[name], 2))).exterior.coords)[:-1])
              for name, key, bounds in (("67", KEY67, [28, 32, 2345, 2788]),
                                         ("49", KEY49, [31, 30, 2355, 2781]))}
    a, b = planes.values()
    route = route_line(a, np.array(saved["route67"]) / sizes["67"])
    base = {name: plane.face for name, plane in planes.items()}
    common, exact, pieces = partition(base, route, [("67", Point(a.to_web(np.array([500, 2590]) / sizes["67"])))])
    # Reproduce this saved exception, with the allowance only on the 49 side.
    allowance = float(np.linalg.norm(a.to_web([1 / sizes["67"][0], 0]) - a.to_web([0, 0])))
    padded = {**exact, "49": base["49"].intersection(exact["49"].buffer(allowance, join_style="mitre"))}
    archived_exact = {name: plane.web(footprint(mask))
                      for (name, plane), mask in zip(planes.items(), saved["ownershipUV"])}
    archived_display = {name: plane.web(footprint(saved["clip" + name])) for name, plane in planes.items()}
    ordinary_static = {name: plane.web(footprint(live[plane.key].mask)) for name, plane in planes.items()}
    variants = {"ordinary": None, "fixed_trim": None, "no_automatic_trim": ordinary_static,
                "historical_base_rectangles": base, "complementary_exact": exact,
                "historical_one_pixel_replay": padded, "saved_ownership": archived_exact,
                "saved_display": archived_display}
    points = {"67": [(204, 2570), (683, 2550), (463, 2500), (1670, 2720)],
              "49": [(918, 199), (1075, 161), (1360, 212), (1203, 156), (1710, 176)]}
    features = [probe(plane, name, xy, sizes[name], UNIVERSITY + "seam.py")
                for name, plane in planes.items() for xy in points[name]]
    reference = unary_union(list(base.values()))
    out = report(planes, reference, variants, features, route.intersection(common))
    out.update(case="archived 49/67 similarity trial", common_area_m2=area(common), assignment=pieces,
               common_web_geometry=mapping(common), working_sources={n: scale_source[n] for n in planes},
               documented_ownership="67 supplies northern houses and transverse alley label. 49 supplies southern houses and shed.",
               evidence=[archive_path, UNIVERSITY + "README.md", UNIVERSITY + "samples.json"],
               allowance={"basis": "one horizontal pixel on the 2400-wide Sheet 67 working scan",
                          "buffer_web_units": allowance, "expanded_layer": "49",
                          "render_scope": "Previously tested corridor and zooms only"},
               archived_comparison={
                   "common_legacy_ft2": legacy_feet2(common),
                   "saved_common_legacy_ft2": saved["areaApproxFt2"],
                   "replay_allowance_legacy_ft2": legacy_feet2(padded["67"].intersection(padded["49"])),
                   "saved_allowance_legacy_ft2": saved["renderAllowanceFt2"],
                   "exact_symmetric_difference_m2": {
                       n: area(exact[n].symmetric_difference(archived_exact[n])) for n in planes},
                   "padded_symmetric_difference_m2": {
                       n: area(padded[n].symmetric_difference(archived_display[n])) for n in planes},
                   "archived_exact_duplicate_web_area": saved["duplicateM2"],
                   "replayed_exact_duplicate_web_area": exact["67"].intersection(exact["49"]).area,
                   "archived_padded_uncovered_web_area": saved["renderUncoveredM2"]},
               proposed_masks=mask_report(planes, padded), exact_ownership_masks=mask_report(planes, exact))
    return out


def replay47(live):
    archived = read_json(MARGINS)["masks"]
    if archived != read_json(LINKED + "47-masks.json") or live[KEY47].region != "full":
        raise ValueError("Linked margin sources disagree")
    composition = read_json(COMPOSITION)["composition"]
    staged_composition = read_json(WAVE + "composition.json")
    if any(composition[name] != staged_composition[name] for name in ("main", "inset")):
        raise ValueError("Linked 65 composition sources disagree")
    planes = {"s47": live[KEY47], **{name: Plane(KEY65, "full", composition[name]["a"], composition[name]["k"])
                                    for name in ("main", "inset")}}
    edge = [[157,2691],[210,2691],[210,2677],[794,2677],[794,2700],[851,2700],[851,2677],
            [1419,2677],[1419,2693],[1488,2693],[1488,2708],[1556,2708]]
    west = [[25,1759],[144,1759],[144,1708],[190,1708],[190,1650],[394,1650],[394,1759],[567,1759]]
    size65, size47 = np.array([2400, 2817]), np.array([2400, 2811])
    a, b, c = planes.values()
    seam_west = a.to_uv(c.to_web(np.array(west) / size65)) * size47
    seam_east = a.to_uv(b.to_web(np.array(edge) / size65)) * size47
    seam_west[-1, 0] = seam_east[0, 0] - 1
    seam_west[:, 1] -= 2
    seam_east[:, 1] -= 2
    seam_west[0, 0] = 28
    rings = {"main": np.array([[672,29],[2356,29],[2356,2783],[1556,2783]] + edge[::-1] +
                              [[157,1890],[25,1890],[25,1782],[672,1782]]) / size65,
             "inset": np.array([[25,580],[435,580],[435,664],[567,664]] + west[::-1]) / size65,
             "s47": np.vstack([seam_west, seam_east, [[1987,900],[2361,900],[2361,2786],[28,2786]]]) / size47}
    regenerated = {n: p.web(footprint(rings[n])) for n, p in planes.items()}
    display = {n: p.web(footprint(archived[n])) for n, p in planes.items()}
    base = {n: p.face for n, p in planes.items()}
    variants = {"ordinary": None, "fixed_trim": None, "no_automatic_trim_prior_linked": base,
                "saved_margin_exception": display, "reconstructed_margin_exception": regenerated}
    points = {"main": [(180,2654),(755,2654),(1464,2654),(770,2661),(818,2685)],
              "inset": [(83,1701),(350,1610),(482,1578),(114,1600)],
              "s47": [(151,552),(588,283),(1291,284),(1574,285),(1860,285),(1899,2560)]}
    features = [probe(p, name, xy, size47 if name == "s47" else size65, LINKED + "margins.py")
                for name, p in planes.items() for xy in points[name]]
    out = report(planes, unary_union(list(base.values())), variants, features)
    out.update(case="47 and linked 65 display exception", evidence=[MARGINS, LINKED + "README.md"],
               documented_ownership="65 inset keeps western houses and small sheds. Saved jogs preserve the alley label and utility detail.",
               allowance={"basis": "historical two working pixels in Sheet 47 y into blank paper",
                          "west_join": "terminal west x placed one working pixel before east start"},
               archived_comparison={
                   "maximum_vertex_delta_uv": {n: float(np.max(np.abs(rings[n] - archived[n]))) for n in planes},
                   "mask_symmetric_difference_m2": {n: area(display[n].symmetric_difference(regenerated[n]))
                                                    for n in planes}},
               proposed_masks=mask_report(planes, regenerated))
    return out


def mask_report(planes, masks):
    return {n: {"key": p.key, "region": p.region, "anchors": p.anchors, **describe_mask(p, masks[n])}
            for n, p in planes.items()}


def compare_input(doc, live):
    layers = doc["placements"]
    if len(layers) != 2:
        raise ValueError("Provide exactly two distinct placement keys with crop provenance")
    for key, evidence in layers.items():
        if (live[key].region != evidence["region"] or not isinstance(evidence["provenance"], str)
                or not evidence["provenance"].strip()):
            raise ValueError("Document the unrotated crop and match the exact repository region")
    planes = {key: live[key] for key in layers}
    route_spec = doc["route"]
    if (route_spec["frame"] != "crop-uv" or not route_spec["provenance"].strip() or
            route_spec["region"] != planes[route_spec["key"]].region):
        raise ValueError("Document the historical route in the named layer's crop frame")
    plane = planes[route_spec["key"]]
    route = route_line(plane, route_spec["coordinates"])
    seeds = []
    for row in doc["ownership_seeds"]:
        coordinates = xy_array(row["route_uv"])
        if coordinates.shape != (2,) or not row["provenance"].strip():
            raise ValueError("Supply each ownership seed's route-frame point and historical rationale")
        seeds.append((row["owner"], Point(plane.to_web(coordinates))))
    common, exact, pieces, variants = proposal(planes, route, seeds, doc.get("trims", {}))
    reference = unary_union([p.face for p in planes.values()])
    result = report(planes, reference, variants, doc.get("features", []), route.intersection(common))
    result.update(common_area_m2=area(common), common_web_geometry=mapping(common),
                  assignment=pieces, crop_evidence=layers,
                  route=route_spec, ownership_seeds=doc["ownership_seeds"], trim_evidence=doc.get("trims", {}),
                  proposed_masks=mask_report(planes, exact))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--replay", choices=("49-67", "47-65"))
    args.add_argument("--input", type=Path)
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()
    try:
        if options.input:
            with options.input.open("rb") as source:
                raw = source.read(262145)
            if len(raw) > 262144:
                raise ValueError("Input exceeds 256 KiB")
            doc = json.loads(raw)
            if len(doc["placements"]) != 2:
                raise ValueError("Choose two placements")
            result = compare_input(doc, views(doc["placements"]))
        else:
            live = views((KEY49, KEY67) if options.replay == "49-67" else (KEY47,))
            result = (replay49 if options.replay == "49-67" else replay47)(live)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, ShapelyError,
            subprocess.CalledProcessError) as exc:
        if options.json:
            print(json.dumps({"status": "requires human review", "reason": str(exc)}))
            return 1
        parser.error(str(exc))
    if options.json:
        print(json.dumps(result, indent=2, allow_nan=False))
        return 0
    print(result.get("case", "Complementary clipping proposal"))
    for name, variant in result["variants"].items():
        scores = variant["coverage"]
        print(name, (f"| overlap {scores['overlap_m2']:.3f} m² | uncovered {scores['uncovered_m2']:.3f} m²"
                     if scores else "| unknown"))
    print("Protected geometry checks", len(result["features"]), "| same-feature replacement unknown")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
