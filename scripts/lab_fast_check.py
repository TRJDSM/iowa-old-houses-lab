"""Offline diagnostic for saved, unsplit East Screen pairs. Never selects a placement."""

import os
os.environ["PROJ_NETWORK"] = "OFF"

import numpy as np

from lab_coordinates import GRID, WEB, grid_xy, viewer_web
from lab_transform import fit_rigid, fit_similarity

CORNERS = np.array([[0., 0.], [1., 0.], [0., 1.]])
SOURCES = ("data/controls/east-screen-01.json", "data/controls/east-screen-02.json")


def indexed(entries):
    result = {}
    for row in entries:
        key = row["key"]
        if key in result:
            raise ValueError(f"Duplicate placement {key}")
        result[key] = row
    return result


def grid(anchors, uv):
    return grid_xy(viewer_web(anchors, uv))


def encode(points):
    web = GRID.transform(*points.T, direction="INVERSE", errcheck=True)
    lon, lat = WEB.transform(*web, direction="INVERSE", errcheck=True)
    return np.column_stack([lat, lon]).tolist()


def rmse(values):
    return float(np.sqrt(np.mean(np.square(values))))


def measure(anchors, samples):
    return np.linalg.norm(grid(anchors, [s[1] for s in samples]) -
                          np.array([s[2] for s in samples]), axis=1)


def compare(samples, before, after):
    old, new = measure(before, samples), measure(after, samples)
    if not np.isfinite([old, new]).all():
        raise ValueError("Nonfinite measurement")
    return {
        "count": len(samples), "before_m": rmse(old), "after_m": rmse(new),
        "worst_after_m": float(max(new)),
        "regressions": [
            {"feature": label, "before_m": float(a), "after_m": float(b)}
            for (label, _, _), a, b in zip(samples, old, new)
            if round(float(b), 2) > round(float(a), 2)
        ],
    }


def affine(uv, target):
    design = np.column_stack([uv, np.ones(len(uv))])
    center = target.mean(axis=0)
    coef, _, rank, _ = np.linalg.lstsq(design, target - center, rcond=None)
    if rank != 3:
        raise ValueError("Degenerate affine controls")
    return np.column_stack([CORNERS, np.ones(3)]) @ coef + center


def score(entry, locked):
    anchors = entry["anchorBefore"]
    observations = entry["observations"]
    fit = [o for o in observations if o["role"] == "fit"]
    held = [o for o in observations if o["role"] == "holdout"]
    if len(fit) < 3 or len(held) < 2 or len(fit) + len(held) != len(observations):
        raise ValueError("Incomplete fit or check groups")
    uv = np.array([o["uv"] for o in fit])
    source = grid(anchors, uv)
    target = np.array([GRID.transform(*WEB.transform(*o["lonLat"])) for o in fit])
    if not np.isfinite(target).all() or np.linalg.matrix_rank(source - source.mean(axis=0)) != 2:
        raise ValueError("Invalid or collinear fit controls")
    checks = [(o["feature"], o["uv"], GRID.transform(*WEB.transform(*o["lonLat"]))) for o in held]
    original = rmse(measure(anchors, checks))
    if abs(original - entry["models"]["original"]["holdoutRMSE_m"]) > .01:
        raise ValueError("Archived holdout score mismatch")
    joins = []
    for s in entry.get("seams", []):
        neighbor = s["neighbor"]
        if neighbor in locked and s["kind"] == "point" and s["neighborRotationCW"] == 0:
            joins.append((neighbor + " " + s["feature"], s["uv"],
                          grid(locked[neighbor], s["neighborUV"])))

    initial = grid(anchors, CORNERS)
    trials = {"shift": initial + np.median(target - source, axis=0)}
    skipped = {}
    for name, solve in (("rigid", fit_rigid), ("similarity", fit_similarity)):
        try:
            trials[name] = solve(source, target).apply(initial)
        except ValueError as exc:
            skipped[name] = str(exc)
    if len(fit) >= 5:
        points = affine(uv, target)
        if np.linalg.det(points[1:] - points[0]) * np.linalg.det(initial[1:] - initial[0]) > 0:
            trials["affine"] = points
        else:
            skipped["affine"] = "Collapsed or reversed orientation"

    results = {}
    for name, points in trials.items():
        trial = encode(points)
        held_score = compare(checks, anchors, trial)
        join_score = compare(joins, anchors, trial) if joins else None
        flags = []
        if held_score["after_m"] >= original:
            flags.append("no overall gain")
        if held_score["regressions"]:
            flags.append("local regression")
        if not join_score:
            flags.append("needs join evidence")
        elif join_score["regressions"]:
            flags.append("join regression")
        results[name] = {"trial_anchors_lat_lon": trial, "held": held_score,
                         "joins": join_score, "flags": flags}
    return {"original_anchors_lat_lon": anchors, "fit_count": len(fit),
            "trials": results, "skipped_models": skipped,
            "excluded_seams": len(entry.get("seams", [])) - len(joins)}


def fast_check(read_json, numbers):
    tracker = indexed(read_json("data/placement-tracker.json")["entries"])
    locks = indexed(read_json("data/approved-anchors.json")["approvals"])
    locked = {key: item["anchors"] for key, item in locks.items()}
    if locked != {k: t["currentAnchors"] for k, t in tracker.items() if t["status"] == "approved"}:
        raise ValueError("Approval lock and current tracker disagree")
    controls = indexed(e for path in SOURCES for e in read_json(path)["entries"])
    rows = []
    for n in dict.fromkeys(numbers):
        key = f"g02629190102:02629_02_1901-{n:04d}:"
        sheet, entry = tracker.get(key), controls.get(key)
        row = {"sheet": n, "key": key}
        if not sheet or not entry or not entry.get("observations"):
            row["skip"] = "no supported unsplit East Screen pairs"
        elif key in locked or sheet["status"] != "deferred":
            row["skip"] = "protected or not deferred"
        elif not (sheet["currentAnchors"] == sheet["originalAnchors"] == entry["anchorBefore"]):
            row["skip"] = "source anchors differ"
        else:
            row.update(score(entry, locked))
        rows.append(row)
    return {"ok": True, "sources": SOURCES, "sheets": rows,
            "scope": "Exploratory replay only. Shared parcel source. No crop, renderer or release check."}


def print_fast_check(result):
    print(result["scope"])
    for row in result["sheets"]:
        if "skip" in row:
            print(row["sheet"], "skipped:", row["skip"])
            continue
        for name, trial in row["trials"].items():
            held, joins = trial["held"], trial["joins"]
            detail = f"held {held['before_m']:.2f} -> {held['after_m']:.2f} m"
            if joins:
                detail += f", joins {joins['before_m']:.2f} -> {joins['after_m']:.2f} m"
            print(row["sheet"], name, detail, "|", ", ".join(trial["flags"]) or "review required")
        for name, reason in row["skipped_models"].items():
            print(row["sheet"], name, "skipped:", reason)
