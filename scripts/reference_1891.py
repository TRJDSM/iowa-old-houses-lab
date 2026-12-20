"""Compatibility interface for the original offline 1891 reference lookup."""

import argparse
import json
from pathlib import Path

from lab_reference import References, VIEWER

ROOT = Path(__file__).resolve().parents[1]
LEGACY_FILES = (*VIEWER, "data/1891/layers.json", "data/1891/masks.geojson", "data/1891/validation.csv")


def load(root, key=None):
    references = References(root, ("1891",))
    index = references.editions["1891"]
    labels = {rid: r["page"] for rid, r in index.regions.items()}

    def overlap(variant):
        coverage = variant.get("editions", {}).get("1891")
        if coverage is None:
            raise ValueError(f"Unavailable 1891 footprint: {variant.get('error')}")
        return {"union_pct": round(coverage["union_pct"], 4),
                "regions_pct": {labels[r["region_id"]]: round(r["percent"], 4)
                                for r in coverage["regions"]}}

    result = {}
    for k in references.entries:
        row = references.placement(k)
        payload = {"status": row["tracker_status"], **overlap(row["ordinary"])}
        for variant, name in (("full_map", "full_map_override"), ("revised_1901", "revised_only_override")):
            geometry = row[variant]
            if "editions" in geometry:
                payload[name] = overlap(geometry)
            elif "error" in geometry:
                raise ValueError(f"Unavailable {variant} footprint for {k}: {geometry['error']}")
        result[k] = payload
    if key is not None and key not in result:
        raise ValueError(f"Unknown exact placement key {key!r}")

    regions = {
        labels[rid]: {"id": r["layer_id"], "method": r["transformation"],
                      "mask": r["mask_status"] == "supported", "controls": r["control_count"],
                      "median_held_out_ft": r["quality"]["median_held_out_ft"],
                      "max_held_out_ft": r["quality"]["max_held_out_ft"]}
        for rid, r in index.regions.items()}
    metadata = references.metadata(())
    report = {"input_sha256": {p: metadata["input_sha256"][p] for p in LEGACY_FILES},
              "limitations": metadata["limitations"],
              "counts": {"placements": len(result),
                         "positive_overlap": sum(row["union_pct"] > 0 for row in result.values()),
                         "at_least_half": sum(row["union_pct"] >= 50 for row in result.values())},
              "placement_lookup": result if key is None else {key: result[key]}, "regions_1891": regions}
    # Keep the public load() tuple and legacy labels. The shared engine keeps stable identities.
    shapes = {labels[rid]: geom for rid, geom in zip(index.ids, index.tree.geometries, strict=True)}
    return report, shapes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", help="Exact 1901 placement ID including part/final colon")
    parser.add_argument("--point", nargs=2, type=float, metavar=("LON", "LAT"))
    args = parser.parse_args()
    try:
        report, shapes = load(ROOT, args.key)
        if args.point:
            from shapely.geometry import Point

            from lab_reference import web_coords

            target = Point(web_coords(args.point))
            report["point"] = {"lon_lat": args.point,
                               "mask_hits": [label for label, geom in shapes.items() if geom.covers(target)]}
            report.pop("placement_lookup")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
