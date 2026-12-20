"""Verify the saved Sheet 28 study grid and replay Sheet 27 or 28 on it."""

from base64 import b64decode
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from math import radians
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import numpy as np
from PIL import Image
from pyproj import __proj_version__, network

from lab_alignment import error_metrics
from lab_alignment_replay import SHEET27, SHEET28, replay_sheet27, replay_sheet28
from lab_coordinates import GRID, WEB, ReferenceRaster, viewer_web
from lab_geographic import measure_role, representative_geodesic
from lab_transform import Transform

REFERENCE = Path("~/oih-data/reference/oih-sheet28-study.json")
BASELINE = "0366f582ad87092a253ca61d00f490e9d886ed3f"
CANDIDATES = "data/controls/sheet28-candidates.json"
LAYERS = ("ortho_1930", "ortho_1950", "ortho_2023_2025_nc")


def load_study(path):
    raw = path.expanduser().read_bytes()
    try:
        study = json.loads(raw)
        if (study["schema"] != "oih-study-export-v1" or study["created"] != "2026-12-16T22:41:28.449Z"
                or study["errors"] or study["baseline"]["commit"] != BASELINE
                or study["baseline"]["blob"] != "e879d2575dd64c9d68e050f62e9c6624d2e5e477"
                or study["baseline"]["repository"] != "TRJDSM/iowa-old-houses"):
            raise ValueError("Study export identity does not match the historical replay")
        parcels = study["parcels"]
        if (parcels["spatialReference"] != {"wkid": 4326}
                or len({f["attributes"]["OBJECTID"] for f in parcels["features"]}) != len(parcels["features"])
                or len(parcels["features"]) != 577 or parcels["expectedCount"] != 577):
            raise ValueError("Unexpected saved parcel export metadata")
        raster = None
        sources = {}
        for name in LAYERS:
            layer = study["aerials"][name]
            url = urlsplit(layer["url"])
            query = parse_qs(url.query)
            if (layer["source"] != name or url.scheme != "https" or url.hostname != "ortho.gis.iastate.edu"
                    or url.path != f"/arcgis/rest/services/ortho/{name}/ImageServer/exportImage"
                    or query.get("bboxSR") != ["3857"] or query.get("imageSR") != ["3857"]
                    or query.get("size") != ["2400,2042"]):
                raise ValueError(f"Unexpected saved source metadata for {name}")
            current = ReferenceRaster.from_returned_extent(layer["dimensions"], layer["extent"])
            if current.size != (2400, 2042) or (raster is not None and current != raster):
                raise ValueError("The three study aerials must share the historical returned grid")
            header, encoded = layer["data"].split(",", 1)
            if not header.startswith("data:image/jpeg;"):
                raise ValueError(f"Unexpected image type for {name}")
            with Image.open(BytesIO(b64decode(encoded, validate=True))) as image:
                if image.format != "JPEG" or image.size != current.size:
                    raise ValueError(f"Stored JPEG header does not match returned dimensions for {name}")
            raster = current
            sources[name] = {
                "host": url.hostname, "service_path": url.path, "requested_bbox": query["bbox"][0],
                "returned_spatial_reference": layer["extent"]["spatialReference"],
            }
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("Incomplete or unsupported saved study metadata") from exc
    return raster, {
        "path": str(path), "sha256": sha256(raw).hexdigest(), "created": study["created"],
        "size": raster.size, "returned_extent_wsen_3857": raster.extent, "aerial_sources": sources,
        "parcel_reference": "Iowa Parcels 2017, ArcGIS FeatureServer layer 0, saved in EPSG:4326",
        "parcel_count": len(parcels["features"]), "baseline": BASELINE,
    }


def anchor_pixels(raster, anchors):
    lat, lon = np.asarray(anchors).T
    web = np.stack(WEB.transform(lon, lat, errcheck=True), axis=-1)
    return raster.from_web(web, convention="outer-edge")


def corroborate_sheet28(raster, record, candidates):
    """Check the native pixel origin and diagnose rounding using preserved evidence."""
    before = anchor_pixels(raster, record["anchorBefore"])
    after = anchor_pixels(raster, record["anchorAfter"])
    rotation, shift = np.asarray(record["transformRowVector"]), np.asarray(record["translationPx"])
    edge_error = float(np.max(np.abs(before @ rotation + shift - after)))
    center_error = float(np.max(np.abs((before - 0.5) @ rotation + shift + 0.5 - after)))
    if edge_error > 1e-6 or center_error < 1e-3:
        raise ValueError("Saved Sheet 28 anchors do not independently corroborate the edge-based grid")

    names = {
        "7th / Park, southeast block corner": "7th/Park SE",
        "6th / Park, southwest block corner": "6th/Park SW",
        "7th / Chestnut, northeast block corner": "7th/Chestnut NE",
        "6th / Chestnut, northwest block corner": "6th/Chestnut NW",
        "6th / High, northwest church parcel corner": "6th/High NW",
        "9th / Pleasant, northeast block corner": "9th/Pleasant NE",
    }
    earlier = {names[row["feature"]]: row for row in candidates["observations"] if row["feature"] in names}
    if len(earlier) != len(names) or candidates["baseline"] != BASELINE:
        raise ValueError("Missing linked Sheet 28 predecessor observations")
    errors = {role: {"baseline": [], "rigid": []} for role in ("fit", "check")}
    for feature, source, target, role in record["points"]:
        if old := earlier.get(feature):
            s = raster.from_web(viewer_web(record["anchorBefore"], old["uv"]), convention="outer-edge")
            t = raster.from_web(WEB.transform(*old["reference_lon_lat"], errcheck=True), convention="outer-edge")
            if not np.allclose(s, source, rtol=0, atol=5e-6) or not np.allclose(t, target, rtol=0, atol=0.05):
                raise ValueError(f"Predecessor coordinates do not support the stored raster convention at {feature}")
            source, target = s, t
        errors[role]["baseline"].append(float(np.linalg.norm(np.asarray(target) - source)))
        errors[role]["rigid"].append(float(np.linalg.norm(np.asarray(target) - (source @ rotation + shift))))
    archived = {row["type"]: row for row in record["models"]}
    diagnostic = {}
    for role, pair in errors.items():
        diagnostic[role] = {}
        for name, values in pair.items():
            rmse = error_metrics(values)["rmse"]
            diagnostic[role][name] = {
                "rmse_px": rmse, "difference_from_archive_px": rmse - archived[name][f"{role}RMSE"],
            }
    return {
        "edge_anchor_max_component_difference_px": edge_error,
        "center_anchor_max_component_difference_px": center_error,
        "linked_predecessor_points": len(earlier),
        "precision_diagnostic_only": diagnostic,
    }


def replay_geographic(read_json, path, sheet, *, study=None):
    if network.is_network_enabled():
        raise ValueError("Set PROJ_NETWORK=OFF before running the offline geographic replay")
    raster, provenance = load_study(path) if study is None else study
    record = read_json(SHEET27 if sheet == 27 else SHEET28)
    if record["baseline"] != BASELINE:
        raise ValueError("The historical control record has a different baseline")
    if sheet == 27:
        replay = replay_sheet27(record)
        shift = replay["translation"]
        px_change = anchor_pixels(raster, record["anchorAfter"]) - anchor_pixels(raster, record["anchorBefore"])
        if not replay["ok"] or not np.allclose(px_change, shift, rtol=0, atol=1e-6):
            raise ValueError("Saved Sheet 27 observations and anchors do not corroborate the reference grid")
        checks = {"anchor_translation_max_component_difference_px": float(np.max(np.abs(px_change - shift)))}
        predictors = {"baseline": Transform(), "translation_median": Transform(target_pivot=shift)}
        rows = {role: replay[role]["measurements"] for role in ("fit", "evaluation")}
        support = {role: {key: replay[role][key] for key in ("count", "source_bounds", "groups")}
                   for role in rows}
        conventions = list(product(("outer-edge", "center-index"), repeat=2))
        limits = ["The Sheet 27 integer picks do not establish their absolute pixel origins. "
                  "Results span four named center/edge scenarios. No scenario is preferred."]
    else:
        replay = replay_sheet28(record)
        checks = corroborate_sheet28(raster, record, read_json(CANDIDATES))
        predictors = {}
        for name, model in replay["models"].items():
            p = model["parameters"]
            predictors[name] = Transform(radians(p["rotation_degrees_x_toward_y"]), p["scale_ratio"],
                                         tuple(p["source_pivot"]), tuple(p["target_pivot"]))
        rows = {role: replay["models"]["baseline"][role]["measurements"] for role in replay["support"]}
        support = replay["support"]
        conventions = [("outer-edge", "outer-edge")]
        limits = ["Sheet 28's output uses the corroborated continuous grid. Its manual picks remain approximate."]
    scenarios = []
    for source, target in conventions:
        options = {"source_convention": source, "target_convention": target}
        witness = rows["evaluation"][0]
        scenarios.append({
            **options,
            "models": {
                name: {
                    "pixel_parameters": transform.parameters(),
                    "roles": {role: measure_role(raster, observations, transform.apply, **options)
                              for role, observations in rows.items()},
                } for name, transform in predictors.items()
            },
            "baseline_geodesic_check": {
                "id": witness["id"], **representative_geodesic(
                    raster, witness["source"], witness["target"], **options),
            },
        })
    return {
        "ok": True, "sheet": sheet, "reference": provenance, "frame_checks": checks,
        "grid_crs": "EPSG:26915", "proj_version": __proj_version__, "operation": GRID.description,
        "operation_reported_accuracy_m": GRID.accuracy,
        "evaluation_status": replay["evaluation_status"],
        "support": support, "shared_groups": replay["shared_groups"], "scenarios": scenarios,
        "limitations": limits + replay["limitations"] + [
            "Results are grid discrepancies from 2017 parcel geometry. Reference registration uncertainty "
            "and historical feature continuity are unbounded here. PROJ operation accuracy is not a parcel error estimate.",
            "Error bins are descriptive observations at named picks, not approval thresholds.",
        ],
    }


def print_geographic(report):
    print(f"Sheet {report['sheet']} | {report['grid_crs']} | {report['evaluation_status']}")
    scenarios = report["scenarios"]
    if len(scenarios) > 1:
        print("Ranges span four pixel-origin scenarios. JSON contains each scenario and named feature.")
    for name, model in scenarios[0]["models"].items():
        print(name)
        for role in model["roles"]:
            group = [scenario["models"][name]["roles"][role] for scenario in scenarios]

            def bounds(state, metric, unit):
                values = [row[state][metric][unit] for row in group]
                low, high = f"{min(values):.3f}", f"{max(values):.3f}"
                return low if low == high else f"{low}–{high}"

            def rmse(unit):
                return f"{bounds('before', 'rmse', unit)} → {bounds('after', 'rmse', unit)} {unit}"

            print(f"  {role} ({group[0]['count']}) | RMSE {rmse('m')} ({rmse('ft')})")
    check = scenarios[0]["baseline_geodesic_check"]
    print(f"Representative baseline | {check['id']} | "
          f"{check['grid']['m']:.3f} m grid / {check['geodesic']['m']:.3f} m WGS84 geodesic")
    print(report["limitations"][0])
    print("The JSON report includes signed components, individual errors, bins and geographic limitations.")
