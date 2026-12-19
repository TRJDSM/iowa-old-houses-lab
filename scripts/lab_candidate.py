"""Score supplied placement states and explain tradeoffs without applying them."""

from collections import Counter
from math import isclose
from statistics import fmean

from shapely.geometry import MultiPoint, Point

from lab_alignment import euclidean_error, signed_residual
from lab_coordinates import WEB, grid_xy, viewer_web
from lab_geographic import distances
from lab_seams import summarize_measurements

ROLES = ("fit", "selection", "evaluation")


def difference(after, before):
    delta = after - before
    # Ignore arithmetic noise at the resolution of double-precision UTM coordinates.
    return 0.0 if isclose(delta, 0.0, rel_tol=0, abs_tol=1e-8) else delta


def compare_measurement(result, original):
    delta = difference(result["distance"]["m"], original["distance"]["m"])
    return {"change": distances(delta),
            "outcome": "worsened" if delta > 0 else "improved" if delta < 0 else "unchanged"}


def outcomes(rows):
    counts = Counter(row["outcome"] for row in rows)
    return {status: counts[status] for status in ("improved", "worsened", "unchanged")}


def summarize(rows, originals=None):
    """Wrap the same seam summary for signed biases and comparable feature changes."""
    groups = summarize_measurements(rows, originals)
    for metric, group in groups.items():
        subset = {key: row for key, row in rows.items() if row["metric"] == metric}
        group["signed_bias"] = {
            axis: distances(fmean(row[axis]["m"] for row in subset.values()))
            for axis in ("east", "north")
        }
        if originals is not None:
            group["changes_vs_original"] = outcomes(
                compare_measurement(row, originals[key]) for key, row in subset.items() if key in originals
            )
    return groups


def unique_controls(controls):
    """Preserve source pointers and exclude an exact pair declared in multiple roles."""
    groups = {}
    for row in controls:
        if row["role"] not in ROLES:
            raise ValueError(f"Unsupported geographic control role {row['role']!r}")
        groups.setdefault((tuple(row["uv"]), tuple(row["lon_lat"])), []).append(row)
    kept, repeated = [], []
    for group in groups.values():
        roles = sorted({row["role"] for row in group})
        if len(group) > 1:
            repeated.append({"ids": [row["id"] for row in group], "roles": roles, "excluded": len(roles) > 1})
        if len(roles) == 1:
            kept.append({**group[0], "source_records": [row["id"] for row in group]})
    return kept, repeated


def spatial_support(controls):
    """Summarize UV coverage and declared groups without treating the hull as validation."""
    fit = MultiPoint([row["uv"] for row in controls if row["role"] == "fit"]).convex_hull
    groups = {}
    for role in ROLES:
        subset = [row for row in controls if row["role"] == role]
        if not subset:
            groups[role] = None
            continue
        parcel_ids = Counter(str(row["parcel"]) for row in subset if row.get("parcel") is not None)
        lineages = Counter(row["lineage"] for row in subset if row.get("lineage"))
        groups[role] = {
            "count": len(subset), "uv_bounds": list(MultiPoint([row["uv"] for row in subset]).bounds),
            "parcel_counts": dict(parcel_ids), "reference_lineage_counts": dict(lineages),
            "outside_fit_hull": (None if fit.is_empty else [
                row["id"] for row in subset if not fit.covers(Point(row["uv"]))
            ]),
        }
    return {
        "fit_hull_type": None if fit.is_empty else fit.geom_type,
        "fit_hull_area_uv2": None if fit.is_empty else fit.area,
        "roles": groups,
        "parcel_roles_shared": sorted({
            str(row["parcel"]) for row in controls if row.get("parcel") is not None
            and sum(str(row["parcel"]) in info["parcel_counts"] for info in groups.values() if info) > 1
        }),
    }


def evaluate_controls(controls, states):
    """Project first, then score geographic targets on each frozen role."""
    controls, repeated = unique_controls(controls)
    support = spatial_support(controls)
    measurements = []
    for row in controls:
        reference = grid_xy(WEB.transform(*row["lon_lat"], errcheck=True)).tolist()
        results = {}
        for name, state in states.items():
            predicted = grid_xy(viewer_web(state["anchors"], row["uv"])).tolist()
            east, north = signed_residual(predicted, reference)
            results[name] = {"metric": "point", "east": distances(east), "north": distances(north),
                             "distance": distances(euclidean_error((east, north)))}
        changes = {name: compare_measurement(result, results["original"])
                   for name, result in results.items() if name != "original"}
        measurements.append({**row, "results": results, "changes_vs_original": changes})

    summary, group_changes = {}, {}
    for name in states:
        summary[name], group_changes[name] = {}, {}
        for role in ROLES:
            rows = [row for row in measurements if row["role"] == role]
            summary[name][role] = summarize(
                {row["id"]: row["results"][name] for row in rows},
                None if name == "original" else {row["id"]: row["results"]["original"] for row in rows},
            ).get("point")
            grouped = {}
            if name != "original":
                for row in rows:
                    if row.get("parcel") is not None:
                        grouped.setdefault(str(row["parcel"]), []).append(row["changes_vs_original"][name])
            group_changes[name][role] = {key: outcomes(values) for key, values in grouped.items()}
    return {"summary": summary, "support": support, "by_parcel_changes": group_changes,
            "duplicates": repeated, "measurements": measurements}


def recommendation(before, after, *, seam_changes, unresolved_boundaries,
                   shared_reference, protected, parcel_changes=None):
    """Explain ordinal evidence comparisons with no acceptance threshold."""
    fit_before, fit_after = before.get("fit"), after.get("fit")
    eval_before, eval_after = before.get("evaluation"), after.get("evaluation")
    eval_delta = (difference(eval_after["rmse"]["m"], eval_before["rmse"]["m"])
                  if eval_after and eval_before else None)
    overfit = (fit_before and fit_after and eval_delta is not None and eval_delta > 0
               and difference(fit_after["rmse"]["m"], fit_before["rmse"]["m"]) < 0)
    local = bool(eval_after and eval_after["changes_vs_original"]["worsened"])
    parcels = (parcel_changes or {}).values()
    improvements = [bool(row["improved"]) for row in parcels]
    flags = {
        "better_fit_worse_evaluation": bool(overfit),
        "better_evaluation_worse_seams": eval_delta is not None and eval_delta < 0 and seam_changes["worsened"] > 0,
        "worse_evaluation_better_seams": eval_delta is not None and eval_delta > 0 and seam_changes["improved"] > 0,
        "local_evaluation_regression": local,
        "evaluation_gains_concentrated_in_some_parcel_groups": any(improvements) and not all(improvements),
        "unresolved_boundaries": unresolved_boundaries,
        "shared_reference_bias_unresolved": shared_reference,
        "protected_placement": protected,
        "no_comparable_evaluation": eval_delta is None,
    }
    if protected:
        label = "further review required"
    elif eval_delta is None:
        label = "insufficient evidence"
    elif flags["better_evaluation_worse_seams"] or flags["worse_evaluation_better_seams"]:
        label = "conflicting evidence"
    elif eval_delta >= 0:
        label = "retain original"
    elif local or unresolved_boundaries or shared_reference:
        label = "further review required"
    else:
        label = "promising experimental candidate"
    return {"label": label, "findings": [key for key, active in flags.items() if active]}
