"""Coordinate conventions for diagnostic work. No fitting or source retrieval."""
from dataclasses import dataclass

import numpy as np
from pyproj import Transformer
from pyproj.enums import TransformDirection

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


def xy_array(values):
    array = np.asarray(values)
    if (array.ndim not in (1, 2) or array.shape[-1] != 2 or array.dtype.kind not in "fiu"
            or not np.isfinite(array).all()):
        raise ValueError("Expected finite x, y coordinates")
    return array.astype(float, copy=False)


@dataclass(frozen=True)
class ReferenceRaster:
    """North-up Web Mercator raster with verified returned outer boundaries."""

    size: tuple
    extent: tuple

    def __post_init__(self):
        if len(self.size) != 2 or any(type(n) is not int or n < 1 for n in self.size):
            raise ValueError("Expected positive integer width and height")
        if (len(self.extent) != 4 or any(type(n) not in (int, float) for n in self.extent)
                or not all(-20037508.35 <= n <= 20037508.35 for n in self.extent)):
            raise ValueError("Expected finite EPSG:3857 outer boundaries")
        west, south, east, north = self.extent
        if west >= east or south >= north:
            raise ValueError("Returned extent must have increasing west/east and south/north bounds")
        object.__setattr__(self, "size", tuple(self.size))
        object.__setattr__(self, "extent", tuple(self.extent))

    @classmethod
    def from_returned_extent(cls, size, extent):
        if not isinstance(extent, dict):
            raise ValueError("Missing returned extent")
        sr = extent.get("spatialReference")
        if (not isinstance(sr, dict) or sr.get("wkid") not in (3857, 102100)
                or sr.get("latestWkid", 3857) != 3857):
            raise ValueError("Expected EPSG:3857 returned extent (Esri WKID 102100 is accepted)")
        if not isinstance(size, (list, tuple)):
            raise ValueError("Missing returned raster dimensions")
        return cls(size, tuple(extent.get(k) for k in ("xmin", "ymin", "xmax", "ymax")))

    @property
    def corners(self):
        west, south, east, north = self.extent
        return np.array([west, north]), np.array([east, south])

    def to_web(self, pixels, *, convention, crop_origin=(0, 0)):
        """Map crop-local x-right/y-down points to EPSG:3857 easting/northing."""
        points = xy_array(pixels) + self.pixel_offset(convention, crop_origin)
        if np.any(points < 0) or np.any(points > self.size):
            raise ValueError("Point outside returned raster")
        return raster_xy(points / self.size, *self.corners)

    def from_web(self, web, *, convention, crop_origin=(0, 0)):
        """Invert the raster transform in the declared pixel convention."""
        upper_left, lower_right = self.corners
        uv = (xy_array(web) - upper_left) / (lower_right - upper_left)
        return uv * self.size - self.pixel_offset(convention, crop_origin)

    @staticmethod
    def pixel_offset(convention, crop_origin):
        origin = xy_array(crop_origin)
        if origin.shape != (2,) or np.any(origin < 0):
            raise ValueError("Expected a nonnegative crop origin in full-raster edge pixels")
        if convention == "center-index":
            return origin + 0.5
        if convention == "outer-edge":
            return origin
        raise ValueError("Declare center-index or outer-edge pixel coordinates")

    def to_lon_lat(self, pixels, *, convention, crop_origin=(0, 0)):
        web = self.to_web(pixels, convention=convention, crop_origin=crop_origin)
        return np.stack(WEB.transform(*web.T, direction=TransformDirection.INVERSE, errcheck=True), axis=-1)

    def to_grid(self, pixels, *, convention, crop_origin=(0, 0)):
        return grid_xy(self.to_web(pixels, convention=convention, crop_origin=crop_origin))

    def from_grid(self, grid, *, convention, crop_origin=(0, 0)):
        web = GRID.transform(*xy_array(grid).T, direction=TransformDirection.INVERSE, errcheck=True)
        return self.from_web(np.stack(web, axis=-1), convention=convention, crop_origin=crop_origin)
