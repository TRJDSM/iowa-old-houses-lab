"""Offline metadata and static coverage for the imported historical Sanborn editions."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
import io
import json
from math import isfinite
import re
from urllib.parse import parse_qs, urlsplit

import numpy as np
from pyproj import network
from shapely import STRtree, get_coordinates, intersection, transform, union_all
from shapely.errors import ShapelyError
from shapely.geometry import Point, box, shape

from lab_alignment import point
from lab_candidate import spatial_support
from lab_clipping import LINKED, crop_rect, footprint
from lab_coordinates import WEB, viewer_web
from lab_transform import centered

EDITIONS = ("1891", "1957")
VOLUMES = {"1891": ("1",), "1957": ("1", "1a", "2", "3", "4")}
CUTOFF = {"1891": "positive union area", "1957": "at least 1% from one individual region"}
LIMITATIONS = (
    "Static EPSG:3857 area from saved masks before PBX or rendering. Overlap identifies search leads.",
    "A missing or unsupported mask gives unknown coverage for that region.",
    "Archived leave-one-control-out errors measure internal consistency. Registration ancestry may be shared.",
    "The dated mosaic may differ from exported region masks, session metadata and imagery.",
    "The 1957 label is a revision endpoint, and the imported control notes do not identify landmarks.",
    "Verify historical correspondence and independent registration before measuring 1901 alignment.",
)
LAYER_URL = "https://oldinsurancemaps.net/layer/"
DATA_AGREEMENT = "https://oldinsurancemaps.net/data-agreement/"
SNAPSHOTS = {"1891": "data/1891/coverage-1901.json", "1957": "data/1957/crosswalk.csv"}
SOURCE_VIEWER = "249983dbc45357a4c9a5175aca550816da912912"
VIEWER = ("review.html", "data/placement-tracker.json", "data/approved-anchors.json")


def unique(rows, identity, label):
    indexed = {}
    for row in rows:
        key = identity(row)
        if key in indexed:
            raise ValueError(f"Duplicate {label} identity {key!r}")
        indexed[key] = row
    return indexed


class Inputs:
    """Track the exact local bytes used by a metadata query."""

    def __init__(self, root):
        self.root = root
        self.hashes = {}

    def text(self, path):
        raw = (self.root / path).read_bytes()
        self.hashes[path] = sha256(raw).hexdigest()
        return raw.decode("utf-8-sig")

    def json(self, path):
        return json.loads(self.text(path))

    def csv(self, path):
        return list(csv.DictReader(io.StringIO(self.text(path))))


def web_coords(coords):
    points = np.asarray(coords, dtype=float)
    if (not np.isfinite(points).all() or np.any(np.abs(points[..., 0]) > 180)
            or np.any(np.abs(points[..., 1]) > 85.05112878)):
        raise ValueError("Coordinates outside the Web Mercator domain")
    return np.stack(WEB.transform(*points.T, errcheck=True), axis=-1)


def check_polygon(geom):
    if geom.geom_type not in ("Polygon", "MultiPolygon") or geom.has_z:
        raise TypeError(f"Expected a two-dimensional polygon, got {geom.geom_type}")
    if geom.is_empty or not np.isfinite(get_coordinates(geom)).all() or not geom.is_valid or geom.area <= 0:
        raise ValueError("Invalid or empty polygon")
    return geom


def imported_mask(raw):
    if raw is None:
        raise ValueError("Null mask geometry")
    if raw["type"] not in ("Polygon", "MultiPolygon"):
        raise TypeError(f"Unsupported geometry {raw['type']}")
    parts = [raw["coordinates"]] if raw["type"] == "Polygon" else raw["coordinates"]
    if not parts or any(not part for part in parts):
        raise ValueError("Empty GeoJSON polygon")
    for part in parts:
        for ring in part:
            if len(ring) < 4 or ring[0] != ring[-1]:
                raise ValueError("GeoJSON polygon ring is not closed")
            if any(len(vertex) != 2 for vertex in ring):
                raise TypeError("Expected two-dimensional GeoJSON polygon coordinates")
    polygon = check_polygon(shape(raw))
    return check_polygon(transform(polygon, web_coords))


def placement_mask(sheet):
    region = sheet.get("r", "full")
    if region != "full" and not region.startswith("pct:"):
        raise TypeError(f"Unsupported crop region {region!r}")
    crop_rect(region)
    return check_polygon(transform(footprint(sheet.get("k")), lambda xy: viewer_web(sheet["a"], xy)))


def placement_key(sheet):
    return sheet["id"] + ":" + (sheet.get("part") or "")


def viewer_inputs(html, tracker, locks, count=260):
    def constant(name):
        match = re.search(rf"\bconst {name}\s*=\s*", html)
        if match is None:
            raise ValueError(f"Missing viewer constant {name}")
        return json.JSONDecoder().raw_decode(html[match.end():])[0]

    sheets = unique(constant("SHEETS"), placement_key, "viewer placement")
    entries = unique(tracker["entries"], lambda row: row["key"], "tracker placement")
    approved = unique(locks["approvals"], lambda row: row["key"], "approved placement")
    if (len(sheets) != count or sheets.keys() != entries.keys() or
            any(sheet["a"] != entries[key]["currentAnchors"] for key, sheet in sheets.items())):
        raise ValueError("Viewer and tracker placement geometry differ")
    if (set(approved) != {key for key, row in entries.items() if row["status"] == "approved"}
            or any(sheets[k]["a"] != row["anchors"] for k, row in approved.items())):
        raise ValueError("Approved geometry or membership differs")

    match = re.search(r"window\.SHEETS_=SHEETS\.map\(s=>\{const a=(\{.*?\})\[", html)
    if match is None:
        raise ValueError("Unsupported Full Map rollback expression")
    rollback = json.loads(match[1])
    if set(rollback) - sheets.keys():
        raise ValueError("Full Map rollback contains an unknown placement")
    # This is the viewer's filter. Cross-check it against the authoritative tracker.
    match = re.search(r'const REVIEWED1901=SHEETS\.filter\(s=>'
                      r'(\[[^\n]*?\])\.includes\(s\.id\+":"\+\(s\.part\|\|""\)\)\);', html)
    if match is not None:
        reviewed = set(json.loads(match[1]))
    else:
        legacy = re.search(r'const REVIEWED1901=SHEETS\.filter\(s=>s\.id\.startsWith\("([^"]+)"\)&&'
                           r'(\[[^\n]*?\])\.includes\(s\.id\.slice\(-4\)\+":"\+\(s\.part\|\|""\)\)\);', html)
        if legacy is None:
            raise ValueError("Unsupported Revised 1901 membership expression")
        prefix = legacy[1]
        reviewed = {prefix + suffix for suffix in json.loads(legacy[2])}
    expected = (set(approved) | set(tracker.get("unchangedReview", ()))
                | {k for k, e in entries.items() if e["status"] == "candidate_pending_review"})
    if reviewed - sheets.keys() or reviewed != expected:
        raise ValueError("Revised 1901 membership differs from tracker")
    variants = {k: {"full_map": {"a": rollback[k]}} for k in rollback}
    first, main, inset = LINKED
    if {main, inset} <= reviewed:
        linked = constant("drawing65")
        if len(linked) != 2:
            raise ValueError("Expected two linked Sheet 65 display layers")
        reviewed = {key for key in reviewed if key.rsplit(":", 1)[0] != main.rsplit(":", 1)[0]
                    or key in (main, inset)}
        for key, drawing in zip((main, inset), linked, strict=True):
            variants.setdefault(key, {})["revised_1901"] = {**drawing, "r": "full"}
        if first in reviewed:
            margin = constant("margin47")
            for key, label in zip(LINKED, ("s47", "main", "inset"), strict=True):
                variants.setdefault(key, {}).setdefault("revised_1901", {})["k"] = margin[label]
    return entries, sheets, reviewed, variants


def source_catalog(inputs, edition):
    tile_data = inputs.json(f"data/{edition}/tiles.json")
    if edition == "1891":
        tile_url = tile_data["tiles"][0]
        url = parse_qs(urlsplit(tile_url).query)["url"][0]
        sources = [{"volume": "1", "map_id": "sanborn02629_002", "url": url,
                    "file": "DSM1891.tif", "bytes": 1277835036,
                    "sha256": "a33dcb6661c2841bfe4f238e28be5f6ccbb11dabfa02e80ff82b5255f638905f",
                    "credits": {"georeferencing": ["nolancrees", "acfc"],
                                "preparation": ["WallyKitty", "nolancrees", "acfc"]}}]
        tile_data = [tile_data]
    else:
        sources = inputs.json("data/1957/sources.json")
    catalog = unique(sources, lambda row: row["volume"], f"{edition} source volume")
    tiles = unique(tile_data, lambda row: parse_qs(urlsplit(row["tiles"][0]).query)["url"][0],
                   f"{edition} tile mosaic URL")
    for s in catalog.values():
        url = s["url"]
        mosaic_date = re.search(r"\d{4}-\d{2}-\d{2}", url)[0]
        s.update(mosaic_date=mosaic_date, metadata_snapshot_date="2026-12-20",
                 provider_map=f"https://oldinsurancemaps.net/map/{s['map_id']}",
                 loc_collection=f"https://www.loc.gov/item/{s['map_id']}/",
                 data_agreement=DATA_AGREEMENT,
                 attribution=tiles[url]["attribution"], mosaic_session_equivalence="unverified",
                 tile_templates=tiles[url]["tiles"],
                 publication_year=1891 if edition == "1891" else 1920 if s["volume"] == "1" else None,
                 revision_through_year=1957 if edition == "1957" else None)
    return catalog


def design_metrics(points):
    try:
        _, xy, _ = centered(np.asarray(points))
    except ValueError:
        return {"rank": 1, "condition": None}
    design = np.column_stack((xy, np.ones(len(xy))))
    singular = np.linalg.svd(design, compute_uv=False)
    rank = int(np.count_nonzero(singular > singular[0] * max(design.shape) * np.finfo(float).eps))
    return {"rank": rank, "condition": float(singular[0] / singular[-1]) if rank == 3 else None}


def quality(layer, controls, score):
    method = layer["method"]
    count = len(controls)
    median = maximum = None
    if score:
        if score["method"] != method or int(score["n"]) != layer["count"]:
            raise ValueError(f"Score metadata differs for layer {layer['id']}")
        median, maximum = (float(score[name]) if score[name] else None
                           for name in ("median_held_out_ft", "max_held_out_ft"))
        if ((median is None) != (maximum is None) or
                (median is not None and not (0 <= median <= maximum < float("inf")))):
            raise ValueError(f"Invalid score for layer {layer['id']}")
    if count != layer["count"]:
        state = "control_count_mismatch"
    elif method == "tps":
        state = "unsupported_spline"
    elif method != "poly1":
        state = "unsupported_model"
    elif count == 3:
        state = "three_control_affine"
    elif count < 3:
        state = "insufficient_controls"
    else:
        state = "scored" if median is not None else "missing_score"
    if median is not None and state != "scored":
        raise ValueError(f"Unexpected withheld score on {state} layer {layer['id']}")
    image = np.array([c["image_xy"] for c in controls])
    support = None
    if count:
        uv = image / np.asarray(layer["size"])
        spatial = spatial_support([{"role": "fit", "uv": xy} for xy in uv])
        support = {"image_bounds_uv": spatial["roles"]["fit"]["uv_bounds"],
                   "image_hull_area_uv2": spatial["fit_hull_area_uv2"],
                   "affine_design": design_metrics(image)}
        if method == "poly1" and count >= 4:
            folds = [design_metrics(np.delete(image, i, axis=0)) for i in range(count)]
            support["rank_deficient_withheld_folds"] = sum(f["rank"] < 3 for f in folds)
            support["worst_full_rank_withheld_condition"] = max(
                (f["condition"] for f in folds if f["condition"] is not None), default=None)
    flags = []
    if state != "scored":
        flags.append(state)
    if support and method == "poly1":
        design = support["affine_design"]
        if design["rank"] < 3 or support.get("rank_deficient_withheld_folds"):
            flags.append("rank_deficient_affine_design")
        if max(design["condition"] or 0, support.get("worst_full_rank_withheld_condition") or 0) >= 100:
            flags.append("ill_conditioned_affine_design")
    if maximum is not None and maximum >= 100:
        flags.append("large_withheld_error_100_ft")
    return {"score_state": state, "archived_score_record_present": score is not None,
            "median_held_out_ft": median, "max_held_out_ft": maximum,
            "spatial_support": support, "flags": flags}


def load_edition(inputs, edition):
    base = f"data/{edition}"
    paths = {name: f"{base}/{name}.{extension}" for name, extension in (
        ("layers", "json"), ("masks", "geojson"), ("controls", "geojson"), ("validation", "csv"))}
    layers = unique(inputs.json(paths["layers"]), lambda row: row["id"], f"{edition} layer")
    slugs = unique(layers.values(), lambda row: row["slug"], f"{edition} slug")
    masks = unique(inputs.json(paths["masks"])["features"],
                   lambda row: row["properties"]["layer"], f"{edition} mask")
    scores = unique(inputs.csv(paths["validation"]), lambda row: int(row["id"]), f"{edition} score")
    volumes = source_catalog(inputs, edition)
    sessions = {}
    high_session = {}
    for volume in VOLUMES[edition]:
        path = f"{base}/sessions{'-vol' + volume if edition == '1957' else ''}.json"
        group = unique(inputs.json(path), lambda row: row["id"], f"{edition} volume {volume} session")
        for session in group.values():
            lid, sid = session["layer"], session["id"]
            if lid not in layers or layers[lid].get("volume", "1") != volume:
                raise ValueError(f"Session {sid} has no layer in {edition} volume {volume}")
            sessions[volume, lid, sid] = (path, session)
            high_session[lid] = max(sid, high_session.get(lid, sid))
    if masks.keys() - slugs.keys() or scores.keys() - layers.keys():
        raise ValueError(f"Unmatched mask or score identity in {edition}")
    controls = defaultdict(list)
    for feature in inputs.json(paths["controls"])["features"]:
        props = feature["properties"]
        geometry = feature["geometry"]
        lid = props["layer"]
        if (lid not in layers or props["session"] != layers[lid]["session"] or
                props.get("volume", "1") != layers[lid].get("volume", "1") or geometry["type"] != "Point"):
            raise ValueError(f"Unmatched {edition} control identity {props['id']}")
        coords = point(geometry["coordinates"])
        web_coords(coords)
        controls[lid].append({"id": props["id"], "image_xy": point(props["image"]),
                              "lon_lat": coords, "note": props["note"], "user": props["username"],
                              "point_list_id": props["listId"]})

    regions, polygons = {}, {}
    for lid, l in sorted(layers.items()):
        volume, slug, sid = l.get("volume", "1"), l["slug"], l["session"]
        rid = f"{edition}:{volume}:{lid}"
        points = list(unique(controls[lid], lambda row: row["id"], f"{rid} control").values())
        session_path, session = sessions.get((volume, lid, sid), (None, None))
        flags = []
        session_mosaic_relation = None
        if session is None:
            flags.append("missing_selected_session")
        else:
            session_points = unique(session["data"]["gcps"]["features"], lambda f: f["properties"]["id"],
                                    f"{rid} selected session control")
            if (session_points.keys() != {p["id"] for p in points}
                    or any(tuple(session_points[p["id"]]["properties"]["image"]) != p["image_xy"]
                           or not np.allclose(session_points[p["id"]]["geometry"]["coordinates"],
                                              p["lon_lat"], atol=1e-10, rtol=0) for p in points)):
                flags.append("control_export_differs_from_selected_session")
            if high_session[lid] != sid:
                flags.append("selected_session_is_not_highest_successful_id")
            if session["data"]["transformation"] != l["method"] or session["data"]["epsg"] != l["epsg"]:
                flags.append("layer_and_session_transformation_metadata_differ")
            session_date = datetime.strptime(session["date"], "%b %d %Y").date().isoformat()
            mosaic_date = volumes[volume]["mosaic_date"]
            if session_date > mosaic_date:
                session_mosaic_relation = "after"
                flags.append("session_newer_than_archived_mosaic")
            else:
                session_mosaic_relation = "before" if session_date < mosaic_date else "same_date"
        mask = masks.get(slug)
        mask_status = "missing_mask"
        message = None
        if mask is not None:
            try:
                if mask["properties"].get("volume", "1") != volume:
                    raise ValueError("Mask volume differs from layer volume")
                polygons[rid] = imported_mask(mask["geometry"])
                mask_status = "supported"
            except TypeError as exc:
                mask_status, message = "unsupported_geometry", str(exc)
            except (ValueError, KeyError, ShapelyError) as exc:
                mask_status, message = "invalid_geometry", str(exc)
        if bool(mask) != bool(l["masked"]):
            flags.append("layer_and_mask_availability_differ")
        score = quality(l, points, scores.get(lid))
        score["flags"] += flags
        regions[rid] = {
            "edition": edition, "volume": volume, "layer_id": lid, "slug": slug, "page": l["page"],
            "session_id": sid, "session_date": session["date"] if session else None,
            "session_date_relative_to_mosaic": session_mosaic_relation,
            "session_user": session["user"] if session else None, "layer_user": l.get("user"),
            "transformation": l["method"], "epsg": l["epsg"], "control_count": l["count"],
            "controls": points, "quality": score, "mask_status": mask_status, "mask_error": message,
            "source_image": l["source"], "source_image_sha256": None, "geotiff": l["geotiff"],
            "image_pixels": l["size"], "image_crop": l["crop"], "layer_url": LAYER_URL + str(lid),
            "provenance": {"source_volume": volume, **paths, "session_file": session_path,
                           "registration": "OldInsuranceMaps contributors; upstream control and independence unverified"},
        }
    return regions, polygons, volumes


class EditionIndex:
    """One regional STRtree per edition, shared by all geographic and placement lookups."""

    def __init__(self, edition, regions, polygons, sources):
        self.edition, self.regions, self.sources = edition, regions, sources
        self.ids = list(polygons)
        self.tree = STRtree(list(polygons.values()))
        self.mask_states = dict(Counter(r["mask_status"] for r in regions.values()))

    def point(self, geometry):
        return sorted(self.ids[i] for i in self.tree.query(geometry, predicate="covered_by"))

    def coverage(self, geometry):
        indices = self.tree.query(geometry, predicate="intersects")
        overlaps = intersection(self.tree.geometries.take(indices), geometry)
        areas = [(self.ids[i], geom, geom.area) for i, geom in zip(indices, overlaps, strict=True)]
        found = sorted(((rid, geom, 100 * area / geometry.area) for rid, geom, area in areas if area > 0),
                       key=lambda item: (-item[2], item[0]))
        hits = []
        qualifying = []
        for rid, geom, share in found:
            candidate = self.edition == "1891" or share >= 1
            item = self.regions[rid]
            hits.append({"region_id": rid, "percent": round(share, 6), "candidate": candidate,
                         "score_state": item["quality"]["score_state"], "flags": item["quality"]["flags"]})
            if candidate:
                qualifying.append(geom)
        union = sum_union([g for _, g, _ in found], geometry.area)
        return {"status": "static_overlap" if found else "no_measured_overlap",
                "union_pct": union, "candidate_union_pct": (
                    union if len(qualifying) == len(found) else sum_union(qualifying, geometry.area)),
                "has_candidates": bool(qualifying), "regions": hits}

    def counts(self):
        return {"regions": len(self.regions), "controls": sum(len(r["controls"]) for r in self.regions.values()),
                "masks": len(self.ids), "mask_states": self.mask_states,
                "transforms": dict(Counter(r["transformation"] for r in self.regions.values())),
                "score_states": dict(Counter(r["quality"]["score_state"] for r in self.regions.values())),
                "quality_flags": dict(Counter(flag for r in self.regions.values() for flag in r["quality"]["flags"]))}


def sum_union(pieces, area):
    return round(100 * union_all(pieces).area / area, 6) if pieces else 0.0


class References:
    def __init__(self, root, editions=EDITIONS):
        network.set_network_enabled(False)
        self.inputs = Inputs(root)
        self.editions = {edition: EditionIndex(edition, *load_edition(self.inputs, edition))
                         for edition in editions}
        self.entries, self.sheets, self.reviewed, self.variants = viewer_inputs(
            self.inputs.text(VIEWER[0]), self.inputs.json(VIEWER[1]), self.inputs.json(VIEWER[2]))

    def measure(self, sheet):
        try:
            geom = placement_mask(sheet)
        except TypeError as exc:
            return {"status": "unsupported_geometry", "error": str(exc)}
        except (ValueError, KeyError, ShapelyError) as exc:
            return {"status": "invalid_geometry", "error": str(exc)}
        return {"status": "measured_static", "region_request": sheet.get("r", "full"),
                "area_web_m2": round(geom.area, 6), "editions": {
                    edition: index.coverage(geom) for edition, index in self.editions.items()}}

    def placement(self, key):
        if key not in self.entries:
            raise ValueError(f"Unknown exact placement key {key!r}")
        sheet = self.sheets[key]
        variant = self.variants.get(key, {})
        ordinary = self.measure(sheet)
        full_map = (self.measure({**sheet, **variant["full_map"]})
                    if "full_map" in variant else {"same_as": "ordinary"})
        revised = (self.measure({**sheet, **variant["revised_1901"]}) if "revised_1901" in variant else
                   {"same_as": "ordinary"} if key in self.reviewed else {"status": "not_displayed"})
        return {"key": key, "tracker_status": self.entries[key]["status"],
                "tracker_report": self.entries[key].get("report"), "status": ordinary["status"],
                "available_editions": [e for e, data in ordinary.get("editions", {}).items() if data["regions"]],
                "candidate_editions": [e for e, data in ordinary.get("editions", {}).items() if data["has_candidates"]],
                "ordinary": ordinary, "full_map": full_map, "revised_1901": revised}

    def metadata(self, selected=None):
        return {
            "limitations": list(LIMITATIONS), "input_sha256": dict(sorted(self.inputs.hashes.items())),
            "editions": {e: {"candidate_cutoff": CUTOFF[e], "counts": d.counts(), "sources": d.sources,
                             "mask_gaps": {rid: {"status": r["mask_status"], "error": r["mask_error"]}
                                           for rid, r in d.regions.items() if r["mask_status"] != "supported"}}
                         for e, d in self.editions.items()},
            "regions": {rid: row for d in self.editions.values() for rid, row in d.regions.items()
                        if selected is None or rid in selected},
        }

    def query(self, *, key=None, lon_lat=None, bounds=None):
        selected = None
        if key is not None:
            row = self.placement(key)
            result = {"placement": row}
            selected = {h["region_id"] for name in ("ordinary", "full_map", "revised_1901")
                        for item in row[name].get("editions", {}).values() for h in item["regions"]}
        elif lon_lat is not None:
            geom = Point(web_coords(lon_lat))
            matches = {e: d.point(geom) for e, d in self.editions.items()}
            result = {"point": {"lon_lat": list(lon_lat), "regions": matches}}
            selected = {rid for ids in matches.values() for rid in ids}
        elif bounds is not None:
            west, south, east, north = bounds
            if not all(isfinite(x) for x in bounds) or not (west < east and south < north):
                raise ValueError("Area requires finite west < east and south < north")
            corners = web_coords([[west, south], [east, north]])
            geom = box(*corners.ravel())
            result = {"area": {"bounds_lon_lat": list(bounds), "area_web_m2": round(geom.area, 6),
                               "editions": {e: d.coverage(geom) for e, d in self.editions.items()}}}
            selected = {h["region_id"] for data in result["area"]["editions"].values() for h in data["regions"]}
        else:
            rows = [self.placement(k) for k in sorted(self.entries)]
            result = {"placements": rows, "summary": self.collection_summary(rows)}
        return {**result, **self.metadata(selected)}

    def snapshots(self):
        """Read saved shares without promoting snapshot labels to new identities."""
        historic = {}
        if "1891" in self.editions:
            old = self.inputs.json(SNAPSHOTS["1891"])
            if old["placement_lookup"].keys() != self.entries.keys():
                raise ValueError("1891 historical snapshot and current placement keys differ")
            labels = {label: f"1891:1:{r['id']}" for label, r in old["regions_1891"].items()}
            historic["1891"] = {
                k: {"union_pct": row["union_pct"],
                    "shares": {labels[label]: pct for label, pct in row["regions_pct"].items()}}
                for k, row in old["placement_lookup"].items()}
        if "1957" in self.editions:
            by_part = unique(self.entries.values(),
                             lambda e: (str(e["sheet"]), e["part"] or ""), "1901 printed sheet/part")
            recorded = {}
            for row in self.inputs.csv(SNAPSHOTS["1957"]):
                key = by_part[row["1901 sheet"], row["part"]]["key"]
                shares = recorded.setdefault(key, {"shares": {}})["shares"]
                lid = row["layer ID"]
                if lid:
                    rid = f"1957:{row['1957 volume']}:{lid}"
                    if rid not in self.editions["1957"].regions or rid in shares:
                        raise ValueError(f"Unmatched or duplicate 1957 historical crosswalk row {key}, {rid}")
                    shares[rid] = float(row["percent of 1901 footprint"])
            if recorded.keys() != self.entries.keys():
                raise ValueError("1957 historical snapshot and current placement keys differ")
            historic["1957"] = recorded
        return historic

    def collection_summary(self, rows):
        historical = self.snapshots()
        scope = {row["key"] for row in rows}
        old_candidates = {}
        for edition, snapshots in historical.items():
            old_candidates[edition] = {k for k, row in snapshots.items() if row.get("union_pct", 0) > 0
                                       or edition == "1957" and row["shares"]}
        by_edition = {}
        for edition in self.editions:
            before = old_candidates[edition] & scope
            after = {row["key"] for row in rows if edition in row["candidate_editions"]}
            positive = sum(edition in row["available_editions"] for row in rows)
            deltas, union_deltas, changed_rows = [], [], []
            compare_tolerance = 0.000051 if edition == "1891" else 0.005001
            for row in rows:
                key = row["key"]
                current = row["ordinary"].get("editions", {}).get(edition)
                if current is None:
                    continue
                stored = historical[edition][key]
                old_shares = stored["shares"]
                new_shares = {h["region_id"]: h["percent"] for h in current["regions"] if h["candidate"]}
                added = sorted(new_shares.keys() - old_shares.keys())
                removed = sorted(old_shares.keys() - new_shares.keys())
                changed = {rid: [old_shares[rid], new_shares[rid]]
                           for rid in sorted(old_shares.keys() & new_shares.keys())
                           if abs(new_shares[rid] - old_shares[rid]) > compare_tolerance}
                deltas.extend(abs(old - new) for old, new in changed.values())
                if "union_pct" in stored:
                    delta = abs(current["union_pct"] - stored["union_pct"])
                    if delta > compare_tolerance:
                        union_deltas.append(delta)
                if added or removed or changed:
                    changed_rows.append({"key": key, "added": added, "removed": removed, "changed_pct": changed})
            by_edition[edition] = {
                "positive_current": positive, "candidate_current": len(after), "historical": len(before),
                "new_candidate_keys": sorted(after - before), "lost_candidate_keys": sorted(before - after),
                "deferred_current": sum(self.entries[k]["status"] == "deferred" for k in after),
                "deferred_historical_using_current_status": sum(
                    self.entries[k]["status"] == "deferred" for k in before),
                "shared_region_pct_max_delta_above_archive_rounding": round(max(deltas), 6) if deltas else None,
                "union_pct_max_delta_above_archive_rounding": round(max(union_deltas), 6) if union_deltas else None,
                "placement_region_differences": changed_rows}
        return {"placements": len(rows), "by_edition": by_edition,
                "historical_combinations": combinations([[e for e, keys in old_candidates.items() if k in keys]
                                                         for k in sorted(scope)]),
                "current_candidate_combinations": combinations([r["candidate_editions"] for r in rows]),
                "current_positive_combinations": combinations([r["available_editions"] for r in rows]),
                "ordinary_geometry_states": dict(Counter(r["status"] for r in rows)),
                "historical_viewer": SOURCE_VIEWER}


def combinations(items):
    return dict(sorted(Counter("+".join(row) or "neither" for row in items).items()))


def print_reference(result):
    if "summary" in result:
        summary = result["summary"]
        print(f"{summary['placements']} exact placements | ordinary static footprints")
        for e, counts in summary["by_edition"].items():
            print(f"{e} | {counts['candidate_current']} current candidates, "
                  f"{counts['positive_current']} positive overlaps, {counts['historical']} archived candidates")
        print("Current candidate combinations", summary["current_candidate_combinations"])
    elif "placement" in result:
        row = result["placement"]
        print(f"{row['key']} | {row['tracker_status']}")
        for name in ("ordinary", "full_map", "revised_1901"):
            variant = row[name]
            if "editions" not in variant:
                print(f"{name} | {variant.get('same_as', variant.get('status'))}")
                continue
            for e, coverage in variant["editions"].items():
                print(f"{name} | {e} union {coverage['union_pct']:.2f}% "
                      f"({sum(h['candidate'] for h in coverage['regions'])} candidates)")
                for hit in coverage["regions"]:
                    region = result["regions"][hit["region_id"]]
                    marker = "" if hit["candidate"] else " (below cutoff)"
                    quality = region["quality"]
                    score = (f" | median/max withheld {quality['median_held_out_ft']:.2f}/"
                             f"{quality['max_held_out_ft']:.2f} ft"
                             if quality["median_held_out_ft"] is not None else "")
                    print(f"  {hit['region_id']} {region['page']} | {hit['percent']:.2f}%{marker} | "
                          f"{', '.join(hit['flags']) or hit['score_state']}{score}")
    elif "point" in result:
        for edition, hits in result["point"]["regions"].items():
            print(f"{edition} | {len(hits)} masks cover point")
            for rid in hits:
                row = result["regions"][rid]
                print(f"  {rid} {row['page']} | {row['quality']['score_state']}")
    else:
        for e, coverage in result["area"]["editions"].items():
            print(f"{e} | union {coverage['union_pct']:.2f}% | {len(coverage['regions'])} intersecting regions")
            for hit in coverage["regions"]:
                region = result["regions"][hit["region_id"]]
                print(f"  {hit['region_id']} {region['page']} | {hit['percent']:.6f}%")
    for edition, info in result["editions"].items():
        if info["mask_gaps"]:
            print(f"{edition} | {len(info['mask_gaps'])} regions with missing or unsupported masks")
    print("Exploratory static comparison. Geographic accuracy and visible building coverage are unknown.")
