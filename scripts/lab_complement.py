"""Continuous overlap and complementary ownership in the viewer's geometry."""

from dataclasses import dataclass
from itertools import combinations

import numpy as np
from shapely import get_coordinate_dimension, get_parts, transform
from shapely.geometry import LineString, Polygon, mapping, shape
from shapely.ops import split, unary_union

from feature_clip import stage
from lab_clipping import UNIT, crop_rect, footprint, trim_footprint
from lab_coordinates import grid_xy, viewer_web, xy_array
from lab_seams import validate_key


@dataclass
class Plane:
    """One exact placement and unrotated returned crop."""

    key: str
    region: str
    anchors: list
    mask: list | None = None

    def __post_init__(self):
        validate_key(self.key)
        crop_rect(self.region)
        origin, upper_right, bottom_left = viewer_web(self.anchors, [[0, 0], [1, 0], [0, 1]])
        self.origin = origin
        self.inverse = np.linalg.inv(np.array([upper_right - origin, bottom_left - origin]))
        self.face = self.web(footprint(self.mask))

    def to_web(self, points):
        return viewer_web(self.anchors, points)

    def to_uv(self, points):
        return (np.asarray(points) - self.origin) @ self.inverse

    def web(self, geometry):
        return transform(geometry, self.to_web)

    def trimmed(self, rectangle):
        return self.web(trim_footprint(footprint(self.mask), rectangle))


def polygons(geometry):
    """Keep every positive-area component, including disconnected slivers."""
    if geometry.geom_type == "Polygon":
        return [] if geometry.is_empty else [geometry]
    if geometry.geom_type in ("MultiPolygon", "GeometryCollection"):
        return [polygon for part in get_parts(geometry) for polygon in polygons(part)]
    return []


def area(geometry):
    """Approximate grid square metres using the local area scale per component.

    Projecting thin polygons by their vertices can turn numerical Web residuals
    into false gaps when one side has more vertices. Scale their Web area
    instead. The centered 2 m finite differences approximate the local Jacobian.
    """
    total = 0.0
    for part in polygons(geometry):
        x, y = part.centroid.coords[0]
        west, east, south, north = grid_xy([[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]])
        total += part.area * abs(np.linalg.det([east - west, north - south])) / 4
    return float(total)


def coverage(reference, layers):
    combined = unary_union(list(layers.values()))
    intersections = {(a, b): layers[a].intersection(layers[b]) for a, b in combinations(layers, 2)}
    duplicate = unary_union(list(intersections.values()))
    # Each additional layer counts only once where it covers already covered ground.
    prior = []
    redundant = 0.0
    for face in layers.values():
        if prior:
            redundant += area(face.intersection(unary_union(prior)))
        prior.append(face)
    return {"reference_m2": area(reference), "union_m2": area(combined),
            "uncovered_m2": area(reference.difference(combined)),
            "added_m2": area(combined.difference(reference)),
            "overlap_m2": area(duplicate),
            "duplicate_coverage_m2": redundant,
            "pairwise_overlap_m2": [
                {"layers": pair, "area_m2": area(face)} for pair, face in intersections.items()],
            "layers_m2": {name: area(face) for name, face in layers.items()}}


def partition(layers, route, seeds):
    """Assign each overlap piece using supplied evidence of which side owns it."""
    if len(layers) != 2 or not route.is_simple or route.is_empty or route.length == 0:
        raise ValueError("Provide two layers and a simple nonzero seam route")
    a, b = layers
    common = layers[a].intersection(layers[b])
    components = polygons(common)
    pieces = [p for component in components for p in polygons(split(component, route))]
    if len(pieces) <= len(components):
        raise ValueError("Seam does not split the overlap. Inspect the route endpoints and shared coverage.")
    if not seeds or any(owner not in layers or sum(p.contains(point) for p in pieces) != 1
                        for owner, point in seeds):
        raise ValueError("Place every ownership seed strictly inside one overlap piece")
    owners = []
    for piece in pieces:
        claimed = {owner for owner, point in seeds if piece.contains(point)}
        if len(claimed) > 1:
            raise ValueError("Conflicting ownership seeds in an overlap piece")
        owners.append(next(iter(claimed), None))
    # The historical two-piece case uses a single seed to identify one side.
    if len(components) == 1 and len(pieces) == 2 and owners.count(None) == 1:
        owners[owners.index(None)] = b if a in owners else a
    if None in owners:
        raise ValueError("Unassigned overlap pieces require explicit ownership seeds")
    if set(owners) != set(layers):
        raise ValueError("The seam must assign shared area to both layers")
    assigned = {name: unary_union([p for p, owner in zip(pieces, owners) if owner == name])
                for name in layers}
    cropped = {a: layers[a].difference(assigned[b]), b: layers[b].difference(assigned[a])}
    return common, cropped, [{"owner": owner, "area_m2": area(piece)} for piece, owner in zip(pieces, owners)]


def describe_mask(plane, face):
    uv = transform(face, plane.to_uv)
    parts = polygons(uv)
    holes = sum(len(p.interiors) for p in parts)
    ring = None
    if len(parts) == 1 and not holes and uv.geom_type == "Polygon" and uv.is_valid:
        points = np.asarray(parts[0].exterior.coords[:-1])
        # The inverse affine can place an edge a few floating-point units outside UV.
        # Preserve the complete geometry in the report even when no ring can be encoded.
        if points.min() >= -1e-9 and points.max() <= 1 + 1e-9:
            bounded = np.clip(points, 0, 1)
            if Polygon(bounded).is_valid:
                ring = bounded.tolist()
    return {"frame": "crop-uv", "geometry": mapping(uv), "polygon_parts": len(parts),
            "holes": holes, "part_areas_uv2": [float(p.area) for p in parts],
            "viewer_ring": ring,
            "viewer_support": "single ring" if ring is not None else "requires human review"}


def feature_report(features, planes, variants, active_route=None):
    results, identities = [], set()
    for feature in features:
        owner = feature["owner"]
        plane = planes[owner]
        fields = ("id", "provenance", "uncertainty")
        if (feature["region"] != plane.region or feature["key"] != plane.key or
                feature["frame"] != "crop-uv" or not all(
                    isinstance(feature.get(k), str) and feature[k].strip() for k in fields)):
            raise ValueError("Protected feature needs the owner's exact key, crop-UV frame and evidence")
        if (owner, feature["id"]) in identities:
            raise ValueError("Repeated protected feature on the same owner")
        identities.add((owner, feature["id"]))
        geometry = shape(feature["geometry"])
        if (geometry.geom_type not in ("Polygon", "MultiPolygon", "LineString", "MultiLineString", "Point")
                or get_coordinate_dimension(geometry) != 2 or not geometry.is_valid
                or geometry.is_empty or not UNIT.covers(geometry)):
            raise ValueError("Supply a valid 2D feature within the owner's crop")
        projected = plane.web(geometry)
        scores = {}
        for name, layers in variants.items():
            boundary = None if layers is None else layers[owner]
            if boundary is None or geometry.geom_type == "Point":
                result = stage(projected, boundary)
            elif boundary.covers(projected):
                result = stage(geometry, UNIT)
            else:
                result = stage(geometry, transform(boundary, plane.to_uv))
            if "units" in result:
                result["units"] = result["units"].replace("full-source", "crop")
            scores[name] = result
        results.append({"feature": feature,
                        "active_route_intersects": (active_route.intersects(projected)
                                                    if active_route is not None else None),
                        "retention": scores, "verified_replacement": "unknown"})
    return results


def route_line(plane, points):
    points = xy_array(points)
    if points.ndim != 2 or len(points) < 2:
        raise ValueError("Supply at least two finite route coordinates")
    return LineString(plane.to_web(points))


def proposal(planes, route, seeds, recorded):
    base = {name: plane.face for name, plane in planes.items()}
    common, exact, pieces = partition(base, route, seeds)
    variants = {"no_automatic_trim": base, "complementary_exact": exact}
    for name in ("ordinary", "fixed_trim"):
        records = recorded.get(name, {})
        if set(records) - planes.keys():
            raise ValueError("Unknown trim placement")
        variants[name] = ({
            key: plane.trimmed(records[key]["rectangle"]) if key in records else None
            for key, plane in planes.items()
        } if records else None)
        if any(not isinstance(row.get("provenance"), str) or not row["provenance"].strip()
               for row in records.values()):
            raise ValueError("Document the provenance of each trim state")
    return common, exact, pieces, variants


def report(planes, reference, variants, features=(), active_route=None):
    feature_checks = feature_report(features, planes, variants, active_route)
    owners = {}
    for check in feature_checks:
        feature = check["feature"]
        owners.setdefault(feature["id"], set()).add(feature["owner"])
    return {"crs": "Continuous EPSG:3857 overlay, locally scaled to EPSG:26915 area",
            "variants": {name: ({"coverage": coverage(reference, layers)} if layers is not None
                                and all(p is not None for p in layers.values())
                                else {"coverage": None, "reason": "Trim evidence unavailable for one or more layers"})
                         for name, layers in variants.items()},
            "features": feature_checks,
            "ownership_conflicts": {key: sorted(names) for key, names in owners.items() if len(names) > 1},
            "replacement": "unknown",
            "interpretation": "Coverage and multiplicity are geometric. Same-feature replacement and rendering require evidence."}
