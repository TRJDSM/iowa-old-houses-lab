"""Read-only relative seam measurements using the continuous viewer geometry."""

from dataclasses import dataclass
import re

import numpy as np
from shapely import Point, transform

from lab_alignment import error_metrics, euclidean_error, point, signed_residual, worst_regression
from lab_clipping import UNIT, crop_rect, footprint
from lab_coordinates import grid_xy, viewer_web
from lab_geographic import distances

KEY = re.compile(r"(g0262919010[12]):02629_0([12])_1901-\d{4}:(?:[a-z]+[0-9]*)?\Z")


def validate_key(key):
    match = KEY.fullmatch(key) if isinstance(key, str) else None
    if not match or match[1][-1] != match[2]:
        raise ValueError(f"Expected an exact source and part placement key, got {key!r}")


@dataclass(frozen=True, order=True)
class Endpoint:
    """An x-right/y-down pick in a named unrotated returned crop."""

    key: str
    region: str
    uv: tuple

    def __post_init__(self):
        validate_key(self.key)
        if not isinstance(self.region, str):
            raise ValueError("Declare the unrotated IIIF crop region")
        crop_rect(self.region)
        object.__setattr__(self, "uv", point(self.uv))


@dataclass(frozen=True)
class Seam:
    source: Endpoint
    target: Endpoint
    # For a normal-only measurement the line passes through target.uv and this second UV.
    target_line_uv: tuple | None = None

    def __post_init__(self):
        if self.source.key == self.target.key:
            raise ValueError("Expected two distinct placements")
        if self.target_line_uv is not None:
            uv = point(self.target_line_uv)
            if uv == self.target.uv:
                raise ValueError("A line needs a nonzero direction")
            object.__setattr__(self, "target_line_uv", uv)

    @property
    def endpoints(self):
        return tuple(sorted((self.source, self.target)))

    @property
    def identity(self):
        line = None if self.target_line_uv is None else (self.target, self.target_line_uv)
        return self.endpoints, line


def measure_seam(seam, geometry, order):
    """Score right minus left in grid units. Geometry maps keys to (region, anchors)."""
    if len(order) != 2 or set(order) != {seam.source.key, seam.target.key}:
        raise ValueError("Comparison order must contain the two observed keys")

    def grid(endpoint, uv):
        if endpoint.key not in geometry:
            raise ValueError(f"Missing anchors for {endpoint.key}")
        region, anchors = geometry[endpoint.key]
        if region != endpoint.region:
            raise ValueError(f"Incompatible crop frame for {endpoint.key}")
        return grid_xy(viewer_web(anchors, uv))

    xy = {e.key: grid(e, e.uv) for e in (seam.source, seam.target)}
    left, right = (xy[k].tolist() for k in order)
    delta = signed_residual(left, right)
    result = {"metric": "point", "left_grid_xy_m": left, "right_grid_xy_m": right}
    if seam.target_line_uv is None:
        magnitude = euclidean_error(delta)
    else:
        along = grid(seam.target, seam.target_line_uv) - xy[seam.target.key]
        length = np.linalg.norm(along)
        if length <= 0:
            raise ValueError("Line direction collapses in the analysis grid")
        normal = np.array([-along[1], along[0]]) / length
        signed_normal = float(normal @ delta)
        delta = normal * signed_normal
        magnitude = abs(signed_normal)
        result.update(metric="normal_only", normal_placement=seam.target.key,
                      unit_normal_en=normal.tolist(), signed_normal=distances(signed_normal))
    result.update(east=distances(float(delta[0])), north=distances(float(delta[1])),
                  distance=distances(magnitude))
    return result


def observed_visibility(endpoint, sheet):
    """Report static crop and mask tests separately from PBX and rendered visibility."""
    region, mask = sheet["region"], sheet["mask_uv"]
    if region != endpoint.region:
        raise ValueError(f"Incompatible crop frame for {endpoint.key}")
    pick = Point(endpoint.uv)
    return {
        "inside_source_crop": UNIT.covers(pick),
        "inside_ordinary_static_mask": footprint(mask).covers(pick),
        "live_pbx_retained": None,
        "rendered_visibility": None,
    }


def grid_footprint(sheet):
    return transform(footprint(sheet["mask_uv"]),
                     lambda uv: grid_xy(viewer_web(sheet["anchors"], uv)))


def geometric_contact(left, right):
    """Approximate contact of current ordinary static footprints before PBX."""
    return footprint_contact(grid_footprint(left), grid_footprint(right))


def footprint_contact(a, b):
    if a.is_empty or b.is_empty or not a.is_valid or not b.is_valid:
        return None
    return {"intersects": a.intersects(b), "gap": distances(a.distance(b)),
            "scope": "current ordinary static masks, straight chords in grid space, before PBX"}


def group_observations(observations):
    """Flag crop-qualified duplicate picks and reciprocal records, preserving every source."""
    groups = {}
    for seam, provenance in observations:
        group = groups.setdefault(seam.endpoints, [])
        prior = [previous for previous, _ in group if previous.identity == seam.identity]
        match = ("duplicate" if seam in prior else "reciprocal_exact"
                 if prior else "same_endpoints_different_definition" if group else "first")
        group.append((seam, {**provenance, "relationship": match}))
    return groups


def summarize_measurements(rows, originals=None):
    """Summarize each metric separately, with trial regressions against its own original."""
    summary = {}
    for metric in ("point", "normal_only"):
        selected = {key: result for key, result in rows.items() if result["metric"] == metric}
        if not selected:
            continue
        values = [result["distance"]["m"] for result in selected.values()]
        group = {"count": len(values), **{k: distances(v) for k, v in error_metrics(values).items()}}
        if originals is not None:
            worst = worst_regression([
                {"id": key, "error_change": result["distance"]["m"] - originals[key]["distance"]["m"]}
                for key, result in selected.items() if key in originals
            ])
            group["worst_regression_vs_original"] = (
                {"id": worst["id"], "increase": distances(worst["increase"])} if worst else None
            )
            group["paired_original_count"] = sum(key in originals for key in selected)
        summary[metric] = group
    return summary
