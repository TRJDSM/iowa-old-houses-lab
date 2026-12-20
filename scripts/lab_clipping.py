"""Static clipping diagnostics in the saved unrotated crop coordinates."""

import os
from pathlib import Path
from zipfile import BadZipFile

from shapely.geometry import LineString, Point, Polygon, box

import lab_inventory
from lab_coordinates import raster_xy

SOURCE = "g02629190101:02629_01_1901-"
LINKED = (SOURCE + "0047:", SOURCE + "0065:a", SOURCE + "0065:c")
MARGINS = "data/controls/65-47-display.json"
COMPOSITION = "data/controls/sheet65c-joint-20261219.json"
RENDERED = "docs/runs/linked-originals/README.md"
UNIVERSITY = "docs/runs/university-overlap/"
UNIT = box(0, 0, 1, 1)
SIDES = {
    "top": [(0, 0), (1, 0)],
    "right": [(1, 0), (1, 1)],
    "bottom": [(0, 1), (1, 1)],
    "left": [(0, 0), (0, 1)],
}


def crop_rect(region):
    """Nominal x0, y0, x1, y1 in full-source UV from the IIIF request."""
    if region == "full":
        return [0, 0, 1, 1]
    prefix, _, values = region.partition(":")
    if prefix != "pct":
        raise ValueError(f"Unsupported crop region {region!r}")
    x, y, w, h = map(float, values.split(","))
    if not (0 <= x < x + w <= 100 and 0 <= y < y + h <= 100):
        raise ValueError(f"Invalid crop region {region!r}")
    return [x / 100, y / 100, (x + w) / 100, (y + h) / 100]


def footprint(mask):
    if mask is None:
        return UNIT
    polygon = Polygon(mask)
    if not polygon.is_valid or polygon.is_empty:
        raise ValueError("Invalid static mask")
    return UNIT.intersection(polygon)


def trim_footprint(face, rectangle):
    """Apply a recorded crop-UV PBX rectangle. Explicit null means no trim."""
    if rectangle is None:
        return face
    x, y, width, height = (rectangle[k] for k in ("x", "y", "w", "h"))
    if not (0 <= x < x + width <= 1 + 1e-12 and 0 <= y < y + height <= 1 + 1e-12):
        raise ValueError("Invalid recorded PBX rectangle")
    return face.intersection(box(x, y, x + width, y + height))


def measure(region, mask, dimensions):
    rect = crop_rect(region)
    kept = footprint(mask)
    fractions = {side: round(kept.intersection(LineString(line)).length, 8)
                 for side, line in SIDES.items()}
    edges = (raster_xy([rect[:2], rect[2:]], [0, 0], dimensions).round(8).ravel().tolist()
             if dimensions is not None else None)
    return {
        "region": region,
        "nominal_source_bounds_uv": rect,
        "nominal_source_bounds_px": edges,
        "mask_uv": mask,
        "retained_crop_fraction": round(kept.area, 8),
        "retained_source_fraction": round(kept.area * (rect[2] - rect[0]) * (rect[3] - rect[1]), 8),
        "crop_edge_retained_fraction": fractions,
        "potential_boundaries": {
            "crop_cuts_source": [side for side, offset in zip(
                ("left", "top", "right", "bottom"), (rect[0], rect[1], 1-rect[2], 1-rect[3]),
            ) if offset > 0],
            "mask_reduces_crop_edge": [side for side, fraction in fractions.items() if fraction < 1],
            "mask_cuts_crop_area": kept.area < 1 - 1e-8,
        },
    }


def control_entry(read, history, key):
    acquisition = history.get(key)
    if acquisition is None:
        return None, None
    path = acquisition["report"]
    report = read(path)
    entry, = (e for e in report.get("entries", [report]) if e["key"] == key)
    return path, entry


def saved_controls(read, history, key, sheets, revised_mask=None):
    path, entry = control_entry(read, history, key)
    if entry is None:
        return None
    own = footprint(sheets[key].get("k"))
    revised = footprint(revised_mask) if revised_mask is not None else None
    picks = [(row["feature"], row["uv"], None) for row in entry.get("observations", [])]
    neighbors = {}
    for tie in entry.get("seams", []):
        neighbor = tie["neighbor"]
        neighbors[neighbor] = neighbors.get(neighbor, 0) + 1
        peer = {
            "key": neighbor,
            "uv": tie["neighborUV"],
            "outside_static": (not footprint(sheets[neighbor].get("k")).covers(Point(tie["neighborUV"]))
                               if neighbor in sheets else None),
        }
        picks.append((tie["feature"], tie["uv"], peer))
    excluded = []
    for feature, uv, peer in picks:
        point = Point(uv)
        outside_crop = not UNIT.covers(point)
        outside_static = not own.covers(point)
        outside_revised = not revised.covers(point) if revised is not None else None
        if outside_static or outside_revised or (peer and peer["outside_static"]):
            excluded.append({
                "feature": feature, "uv": uv, "outside_crop": outside_crop,
                "outside_static": outside_static, "outside_revised": outside_revised,
                "neighbor": peer,
            })
    return {"report": path, "saved_pick_count": len(picks), "excluded_picks": excluded,
            "neighbor_tie_counts": neighbors}


def load_inputs(read, history_path):
    sheets = {s["id"] + ":" + s.get("part", ""): s
              for s in read("data/baseline-1901.json")["sheets"]}
    archive_dir = Path(os.environ.get("OIH_ARCHIVE_DIR", "~/oih-data/archives")).expanduser()
    try:
        inventory = lab_inventory.inventory(archive_dir) if any(archive_dir.glob("*.zip")) else {}
    except (BadZipFile, KeyError) as exc:
        raise ValueError(f"Invalid archive inventory: {exc}") from exc
    return sheets, read(history_path)["byKey"], inventory


def diagnose(read, inputs, entry):
    sheets, history, inventory = inputs
    key = entry["key"]
    source = key.rsplit(":", 1)[0]
    sheet = sheets[key]
    scan = inventory.get(source)
    size = [scan["width"], scan["height"]] if scan else None
    acquisition = history.get(key, {})
    result = {
        "key": key,
        "tracker_status": entry["status"],
        "original_scan": {"pixels": size, "inventory_member": scan["member"] if scan else None},
        "historical_response": {
            "pixels": acquisition.get("sourcePixels"), "url": acquisition.get("source"),
        },
        "placement_static": measure(sheet.get("r", "full"), sheet.get("k"), size),
        "display_exception": None,
        "complementary_trial": None,
        "same_scan_parts": sorted(k for k in sheets if k != key and k.rsplit(":", 1)[0] == source),
        "pbx": {"ordinary_view": "first-load dependent", "live_trim": None},
        "rendered_visibility": None,
        "building_coverage": None,
    }
    revised_mask = None
    if key in LINKED:
        record = read(MARGINS)
        masks = record["masks"]
        if key == LINKED[0]:
            revised_mask = masks["s47"]
            layers = {"sheet47": measure(sheet.get("r", "full"), revised_mask, size)}
            previous = None
        else:
            layers = {name: measure("full", masks[name], size) for name in ("main", "inset")}
            composition = read(COMPOSITION)["composition"]
            previous = {name: measure("full", composition[name]["k"], size)
                        for name in ("main", "inset")}
        result["display_exception"] = {
            "record": MARGINS, "operation": record["operation"], "view": "Revised 1901",
            "layers": layers, "linked_with": [k for k in LINKED if k != key],
            "prior_linked_layers": previous,
            "prior_composition_record": COMPOSITION if previous else None,
            "pbx": "disabled for these layers",
            "saved_render_evidence": RENDERED,
            "saved_render_scope": "Safari zooms 17, 19 and 20, bounded LOC samples",
        }
    trials = {SOURCE + "0049:": ("clip49", SOURCE + "0067:"),
              SOURCE + "0067:": ("clip67", SOURCE + "0049:")}
    if key in trials:
        mask_name, partner = trials[key]
        path = UNIVERSITY + "refined-seam.json"
        trial = read(path)
        result["complementary_trial"] = {
            "record": path, "partner": partner, "applied_in_viewer": False,
            "mask_uv": trial[mask_name], "saved_render_evidence": UNIVERSITY + "README.md",
            "scope": "Paired corridor test with PBX off and a source-pixel allowance on 49. "
                     "West-block transfer worsened. No general coverage finding.",
        }
    if key in (SOURCE + "0063:", SOURCE + "0073:"):
        result["pbx"]["saved_render_evidence"] = "experiments/renderer-20261218/README.md"
    result["historical_controls"] = saved_controls(read, history, key, sheets, revised_mask)
    return result
