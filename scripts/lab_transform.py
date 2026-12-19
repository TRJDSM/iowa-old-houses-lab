"""Least-squares proper planar transformations in a common Cartesian frame."""

from dataclasses import dataclass
from math import atan2, cos, degrees, isfinite, sin

import numpy as np

from lab_alignment import point

ORIGIN = (0, 0)
# Reject numerically unresolvable handedness in the normalized cross covariance.
MIN_SINGULAR_RATIO = 1e-12


def coordinates(values):
    array = np.asarray(values)
    if (array.ndim not in (1, 2) or array.shape[-1] != 2
            or array.dtype.kind not in "fiu" or not np.isfinite(array).all()):
        raise ValueError("Expected finite numeric x, y coordinates")
    with np.errstate(over="raise", invalid="raise"):
        try:
            return array.astype(float, copy=False)
        except FloatingPointError as exc:
            raise ValueError("Coordinates exceed float64 range") from exc


@dataclass(frozen=True)
class Transform:
    """Map row vectors as (p - source_pivot) @ R * scale + target_pivot."""

    angle: float = 0.0  # Radians, positive turns +x toward +y.
    scale: float = 1.0
    source_pivot: tuple = ORIGIN
    target_pivot: tuple = ORIGIN

    def __post_init__(self):
        if not isfinite(self.angle) or not isfinite(self.scale) or self.scale <= 0:
            raise ValueError("Expected a finite angle and positive finite scale")
        object.__setattr__(self, "source_pivot", point(self.source_pivot))
        object.__setattr__(self, "target_pivot", point(self.target_pivot))

    @property
    def rotation(self):
        c, s = cos(self.angle), sin(self.angle)
        return np.array([[c, s], [-s, c]])

    def apply(self, points):
        with np.errstate(over="ignore", invalid="ignore"):
            result = (coordinates(points) - self.source_pivot) @ self.rotation * self.scale
            result = result + self.target_pivot
        if not np.isfinite(result).all():
            raise ValueError("Transformed coordinates exceed float64 range")
        return result

    def inverse(self):
        """Invert the mapping by swapping the pivots and undoing scale and rotation."""
        return Transform(-self.angle, 1 / self.scale, self.target_pivot, self.source_pivot)

    def then(self, following):
        """Apply this transform first and following second, in the same frame."""
        return Transform(self.angle + following.angle, self.scale * following.scale,
                         self.source_pivot, tuple(following.apply(self.target_pivot).tolist()))

    def parameters(self):
        return {
            "rotation_degrees_x_toward_y": degrees(atan2(sin(self.angle), cos(self.angle))),
            "rotation_row_vector": self.rotation.tolist(),
            "scale_ratio": self.scale,
            "translation": self.apply(ORIGIN).tolist(),
            "source_pivot": self.source_pivot,
            "target_pivot": self.target_pivot,
        }


def matched_coordinates(source, target, minimum):
    x, y = coordinates(source), coordinates(target)
    if x.ndim != 2 or x.shape != y.shape or len(x) < minimum:
        raise ValueError(f"Expected at least {minimum} matched fitting pairs")
    return x, y


def fit_least_squares_translation(source, target):
    """Minimize total squared radial error with the mean point displacement."""
    x, y = matched_coordinates(source, target, 1)
    with np.errstate(over="raise", invalid="raise"):
        try:
            shift = np.sum((y - x) / len(x), axis=0)
        except FloatingPointError as exc:
            raise ValueError("Fitting displacement exceeds float64 range") from exc
    return Transform(target_pivot=tuple(shift.tolist()))


def centered(points):
    # Subtract a nearby point first to avoid summing large absolute coordinates.
    local = points - points[0]
    mean = np.sum(local / len(local), axis=0)
    deviations = local - mean
    span = float(np.max(np.abs(deviations)))
    if span == 0:
        raise ValueError("Degenerate fitting geometry: coincident points")
    return points[0] + mean, deviations / span, span


def fit_proper_transform(source, target, *, uniform_scale):
    x, y = matched_coordinates(source, target, 3)
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        try:
            cx, x, span_x = centered(x)
            cy, y, span_y = centered(y)
            u, singular, vt = np.linalg.svd(x.T @ y)
        except (FloatingPointError, np.linalg.LinAlgError) as exc:
            raise ValueError("Fitting geometry is outside the numerical range of the solver") from exc
    if singular[1] <= MIN_SINGULAR_RATIO * singular[0]:
        raise ValueError("Degenerate fitting geometry: insufficient two-dimensional support")
    rotation = u @ vt
    if np.linalg.det(rotation) < 0:
        raise ValueError("Fitting correspondences favor a reflection")
    scale = 1.0
    if uniform_scale:
        scale = (span_y / span_x) * float(singular.sum() / np.sum(x * x))
    return Transform(atan2(rotation[0, 1], rotation[0, 0]), scale,
                     tuple(cx.tolist()), tuple(cy.tolist()))


def fit_rigid(source, target):
    """Fit a least-squares rotation and translation with scale fixed to one."""
    return fit_proper_transform(source, target, uniform_scale=False)


def fit_similarity(source, target):
    """Fit a least-squares rotation, translation and positive uniform scale."""
    return fit_proper_transform(source, target, uniform_scale=True)
