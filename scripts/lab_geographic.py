"""Score existing raster-space predictions in Des Moines grid metres and feet."""

from bisect import bisect_left
from math import isfinite

import numpy as np
from pyproj import Geod

from lab_alignment import error_metrics, euclidean_error, signed_residual, worst_regression

METRES_PER_FOOT = 0.3048
BINS = ("0–2", "over 2–5", "over 5–10", "over 10–20", "over 20")
GEODESIC = Geod(ellps="WGS84")


def feet(metres):
    return metres / METRES_PER_FOOT


def error_bin(error_m):
    if not isfinite(error_m) or error_m < 0:
        raise ValueError("Expected a finite nonnegative radial error")
    return BINS[bisect_left([limit * METRES_PER_FOOT for limit in (2, 5, 10, 20)], error_m)]


def distances(metres):
    return {"m": metres, "ft": feet(metres)}


def measure_role(raster, rows, predict, *, source_convention, target_convention):
    """Measure an unchanged and precomputed model on the same named pairs."""
    source = np.asarray([row["source"] for row in rows])
    target = np.asarray([row["target"] for row in rows])
    predicted = predict(source)
    before_xy = raster.to_grid(source, convention=source_convention)
    after_xy = raster.to_grid(predicted, convention=source_convention)
    target_xy = raster.to_grid(target, convention=target_convention)
    measurements = []
    for row, start, end, reference in zip(rows, before_xy, after_xy, target_xy, strict=True):
        result = {key: row[key] for key in ("id", "group") if key in row}
        result["reference_grid_xy_m"] = reference.tolist()
        for name, mapped in (("before", start), ("after", end)):
            east, north = signed_residual(mapped.tolist(), reference.tolist())
            radial = euclidean_error((east, north))
            result[name] = {
                "predicted_grid_xy_m": mapped.tolist(),
                "east": distances(east), "north": distances(north),
                "radial": distances(radial), "error_bin_ft": error_bin(radial),
            }
        result["improvement"] = distances(result["before"]["radial"]["m"] - result["after"]["radial"]["m"])
        measurements.append(result)
    summary = {}
    for name in ("before", "after"):
        metrics = error_metrics([row[name]["radial"]["m"] for row in measurements])
        summary[name] = {key: distances(value) for key, value in metrics.items()}
        bins = [row[name]["error_bin_ft"] for row in measurements]
        summary[name]["error_bins_ft"] = {label: bins.count(label) for label in BINS}
    worst = worst_regression([
        {"id": row["id"], "error_change": -row["improvement"]["m"]} for row in measurements
    ])
    return {
        "count": len(measurements), **summary,
        "improvement": {
            key: distances(summary["before"][key]["m"] - summary["after"][key]["m"])
            for key in ("rmse", "median_error", "maximum_error")
        },
        "worst_regression": {"id": worst["id"], "increase": distances(worst["increase"])} if worst else None,
        "measurements": measurements,
    }


def representative_geodesic(raster, source, target, *, source_convention, target_convention):
    """Independent WGS84 geodesic comparison for one pair projected to the grid."""
    a = raster.to_lon_lat(source, convention=source_convention)
    b = raster.to_lon_lat(target, convention=target_convention)
    grid_a = raster.to_grid(source, convention=source_convention)
    grid_b = raster.to_grid(target, convention=target_convention)
    grid = euclidean_error(signed_residual(grid_a.tolist(), grid_b.tolist()))
    _, _, geodesic = GEODESIC.inv(*a, *b)
    return {"grid": distances(grid), "geodesic": distances(geodesic),
            "grid_minus_geodesic": distances(grid - geodesic)}
