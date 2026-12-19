"""Fit and score translations in a common, explicitly declared 2D frame."""

from math import hypot, isfinite, sqrt
from statistics import fmean, median
from sys import float_info


def point(value):
    """Validate a pair of finite numeric coordinates."""
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("Expected a two-coordinate point")
    for component in value:
        if type(component) not in (int, float) or not -float_info.max <= component <= float_info.max:
            raise ValueError("Coordinates must be finite numbers")
    return tuple(value)


def displacement(source, target):
    """Return the vector from source to target."""
    x, y = point(source)
    tx, ty = point(target)
    return point((tx - x, ty - y))


def median_translation(fit_pairs):
    """Fit from an iterable of (source, target) pairs with no evaluation input."""
    offsets = [displacement(source, target) for source, target in fit_pairs]
    if not offsets:
        raise ValueError("At least one fitting pair is required")
    dx, dy = zip(*offsets)
    return point((median(dx), median(dy)))


def signed_residual(predicted, target):
    """Return target minus predicted in native axis order."""
    return displacement(predicted, target)


def euclidean_error(residual):
    """Return the radial error of a signed residual."""
    error = hypot(*point(residual))
    if not isfinite(error):
        raise ValueError("Euclidean error exceeds floating-point range")
    return error


def error_metrics(errors):
    """Summarize a nonempty sequence of Euclidean errors."""
    maximum = max(errors)
    rmse = maximum * sqrt(fmean((error / maximum) ** 2 for error in errors)) if maximum else 0.0
    return {
        "rmse": rmse,
        "median_error": median(errors),
        "maximum_error": maximum,
    }


def worst_regression(measurements):
    """Find the largest positive after-minus-before error, if present."""
    worst = max(measurements, key=lambda row: row["error_change"], default=None)
    if worst is not None and worst["error_change"] > 0:
        return {"id": worst["id"], "increase": worst["error_change"]}
    return None


def validate_frame(frame):
    if not isinstance(frame, dict) or not isinstance(frame.get("id"), str) or not frame["id"].strip():
        raise ValueError("A nonempty coordinate frame ID is required")
    axes = frame.get("axes")
    if (not isinstance(axes, list) or len(axes) != 2
            or axes[0] not in ("right", "left", "east", "west")
            or axes[1] not in ("down", "up", "north", "south")):
        raise ValueError("Declare horizontal and vertical axis directions in x, y order")
    common = {"id", "kind", "unit", "axes"}
    if frame.get("kind") == "raster":
        size = frame.get("size")
        if (frame.get("unit") != "px" or axes != ["right", "down"]
                or frame.get("convention") not in ("center-index", "outer-edge", "shared-raster-pick")
                or not isinstance(size, list) or len(size) != 2
                or any(type(length) is not int or not 0 < length <= 2**52 for length in size)
                or set(frame) != common | {"convention", "size"}):
            raise ValueError("Declare raster dimensions, right/down axes and a shared pixel convention")
    elif (frame.get("kind") != "cartesian" or set(frame) != common
          or frame.get("unit") not in ("m", "cm", "mm", "km", "ft", "us-ft", "in", "yd")):
        raise ValueError("Declare a Cartesian plane with a supported common linear unit")


def raster_point(value, frame):
    xy = point(value)
    convention = frame["convention"]
    for coordinate, size in zip(xy, frame["size"]):
        if convention == "center-index":
            # Fractional center indices are measured from the first pixel center.
            inside = -0.5 <= coordinate <= size - 0.5
        elif convention == "outer-edge":
            inside = 0 <= coordinate <= size
        else:
            inside = 0 <= coordinate < size
        if not inside:
            raise ValueError("Point outside declared raster bounds")
    return xy


def score_residuals(rows, residual_after):
    measurements = []
    for row in rows:
        origin, target = row["source"], row["target"]
        before = signed_residual(origin, target)
        after = residual_after(origin, target, before)
        before_error = euclidean_error(before)
        after_error = euclidean_error(after)
        measurements.append({
            **row, "before_residual": before, "after_residual": after,
            "before_error": before_error, "after_error": after_error,
            "error_change": after_error - before_error,
        })
    x, y = zip(*(row["source"] for row in rows))
    return {
        "count": len(rows),
        "source_bounds": {"min": [min(x), min(y)], "max": [max(x), max(y)]},
        "groups": sorted({row["group"] for row in rows if "group" in row}),
        "before": error_metrics([row["before_error"] for row in measurements]),
        "after": error_metrics([row["after_error"] for row in measurements]),
        "worst_regression": worst_regression(measurements),
        "measurements": measurements,
    }


def score_group(rows, shift):
    """Score a translation while keeping baseline and after residuals separate."""
    return score_residuals(rows, lambda source, target, before: signed_residual(shift, before))


def validate_dataset(dataset, roles=("fit", "evaluation")):
    if not isinstance(dataset, dict):
        raise ValueError("Expected a point-pair dataset object")
    source_frame = dataset.get("source_frame")
    target_frame = dataset.get("target_frame")
    validate_frame(source_frame)
    validate_frame(target_frame)
    if source_frame != target_frame:
        raise ValueError("Source and target must use identical coordinate frames")

    ids, pairs = set(), set()
    partitions = {}
    for role in roles:
        rows = dataset.get(role)
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"At least one {role} observation is required")
        partitions[role] = []
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"Expected a {role} observation object")
            label = row.get("id")
            if not isinstance(label, str) or not label.strip() or label in ids:
                raise ValueError("Observation IDs must be nonempty and unique across all splits")
            cleaned = {"id": label}
            if "group" in row:
                if not isinstance(row["group"], str) or not row["group"].strip():
                    raise ValueError(f"{label}: group must be a nonempty string")
                cleaned["group"] = row["group"]
            for key in ("source", "target"):
                value = row.get(key)
                cleaned[key] = (raster_point(value, source_frame) if source_frame["kind"] == "raster"
                                else point(value))
            pair = cleaned["source"], cleaned["target"]
            if pair in pairs:
                raise ValueError(f"{label}: duplicate coordinate pair")
            ids.add(label)
            pairs.add(pair)
            partitions[role].append(cleaned)

    return source_frame, partitions


def analyze_translation(dataset):
    """Validate the pipeline dataset, fit only the fit split and score both."""
    source_frame, partitions = validate_dataset(dataset)
    shift = median_translation((row["source"], row["target"]) for row in partitions["fit"])
    fit = score_group(partitions["fit"], shift)
    evaluation = score_group(partitions["evaluation"], shift)
    return {
        "ok": True,
        "frame": source_frame,
        "baseline_translation": (0, 0),
        "translation": shift,
        "evaluation_status": "independence unverified",
        "fit": fit,
        "evaluation": evaluation,
        "shared_groups": sorted(set(fit["groups"]) & set(evaluation["groups"])),
        "limitations": [
            "Bounds describe sampled source coordinates only. Accuracy between or beyond points is unknown.",
            "Shared linework or reference registration can correlate errors across both splits.",
        ],
    }
