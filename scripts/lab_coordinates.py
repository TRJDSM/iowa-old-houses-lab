"""Coordinate conventions for diagnostic work. No fitting or source retrieval."""
import numpy as np
from pyproj import Transformer

WEB = Transformer.from_crs(4326, 3857, always_xy=True)
GRID = Transformer.from_crs(3857, 26915, always_xy=True)


def pixel_center(index, size):
    """Zero-based pixel indices to normalized coordinates from outer edges."""
    p, wh = np.asarray(index), np.asarray(size)
    if (wh.shape != (2,) or np.any(wh <= 0) or not np.isfinite(wh).all()
            or not np.isfinite(p).all() or np.any(p < 0) or np.any(p >= wh)):
        raise ValueError("Invalid raster or index")
    return (p + 0.5) / wh


def clockwise(uv, turns=1):
    """Apply quarter turns in image space, negative turns undo display rotation."""
    p = np.asarray(uv, dtype=float)
    for _ in range(turns % 4):
        p = np.stack([1-p[..., 1], p[..., 0]], axis=-1)
    return p


def raster_xy(uv, upper_left, lower_right):
    """Use verified outer edges, in scan pixels or returned GIS coordinates."""
    a, b = np.asarray(upper_left), np.asarray(lower_right)
    if np.any(a == b) or not np.isfinite([a, b]).all():
        raise ValueError("Invalid extent")
    return a + np.asarray(uv) * (b-a)


def viewer_web(anchors_lat_lon, uv):
    """Continuous SCV interpolation, before Leaflet screen rounding and clipping."""
    a = np.asarray(anchors_lat_lon, dtype=float)
    if a.shape != (3, 2) or not np.isfinite(a).all() or np.any(abs(a[:, 0]) > 85.051129) or np.any(abs(a[:, 1]) > 180):
        raise ValueError("Expected three Web Mercator compatible lat/lon anchors")
    points = np.column_stack(WEB.transform(a[:, 1], a[:, 0], errcheck=True))
    axes = points[1:] - points[0]
    if np.linalg.matrix_rank(axes) != 2:
        raise ValueError("Degenerate anchors")
    return points[0] + np.asarray(uv) @ axes


def grid_xy(web_xy):
    """Des Moines analysis grid in metres. Supply a point or N by 2 array."""
    return np.stack(GRID.transform(*np.asarray(web_xy).T, errcheck=True), axis=-1)
