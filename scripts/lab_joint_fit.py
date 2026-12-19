"""Bounded diagnostic translations in NAD83 / UTM 15N. No placement writes."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
import math

import numpy as np
from pyproj import network
from pyproj.enums import TransformDirection

from lab_alignment import point
from lab_candidate import compare_measurement, summarize
from lab_coordinates import GRID, WEB, grid_xy, viewer_web
from lab_geographic import distances
from lab_seams import Endpoint, Seam, measure_seam

GROUPS = ("feature", "block", "street", "parcel", "family")
GRID_SAMPLE = np.array(list(product(np.linspace(0, 1, 11), repeat=2)))


def translated(anchors, shift):
    """Translate the three anchors in grid space and check continuous SCV reproduction."""
    source = grid_xy(viewer_web(anchors, [(0, 0), (1, 0), (0, 1)]))
    inverse = TransformDirection.INVERSE
    web = GRID.transform(*(source + shift).T, direction=inverse, errcheck=True)
    lon, lat = WEB.transform(*web, direction=inverse, errcheck=True)
    proposal = np.column_stack((lat, lon)).tolist()
    actual = grid_xy(viewer_web(proposal, GRID_SAMPLE))
    intended = grid_xy(viewer_web(anchors, GRID_SAMPLE)) + shift
    return proposal, float(np.max(np.linalg.norm(actual - intended, axis=1)))


def measure(row, geometry):
    key = row["key"]
    if "peer" in row:
        return measure_seam(row["seam"], geometry, (key, row["peer"]))
    predicted = grid_xy(viewer_web(geometry[key][1], row["uv"]))
    delta = row["target_m"] - predicted
    return {"metric": "point", "east": distances(float(delta[0])), "north": distances(float(delta[1])),
            "distance": distances(float(np.linalg.norm(delta)))}


def positive(value, limit):
    return type(value) in (float, int) and 0 < value <= limit


def labels(record, names):
    for name in names:
        if not isinstance(record.get(name), str) or not record[name].strip():
            raise ValueError(f"Missing documented {name}")


def prepare(doc, current):
    if doc["version"] != 1 or doc["crs"] != "EPSG:26915" or type(doc["synthetic"]) is not bool:
        raise ValueError("Expected v1 EPSG:26915 translation experiment")
    labels(doc, ("experiment", "rule"))
    sheets = doc["placements"]
    if not (2 <= len(sheets) <= 12 and 1 <= len(doc["observations"]) <= 96
            and positive(doc["max_shift_m"], 100)):
        raise ValueError("Require 2–12 placements, 1–96 records and a shift bound up to 100 m")
    geometry, free = {}, []
    for key, sheet in sorted(sheets.items()):
        Endpoint(key, sheet["region"], (0, 0))
        viewer_web(sheet["anchors"], (0, 0))
        if type(sheet["approved"]) is not bool or type(sheet.get("fixed", False)) is not bool:
            raise ValueError("Declare boolean locks")
        if doc["synthetic"]:
            if key in current or not key.split(":")[1].split("-")[-1].startswith("9"):
                raise ValueError("Use fictional 9xxx scan numbers only for synthetic data")
        else:
            live = current[key]
            if any(live[field] != sheet[field] for field in ("approved", "anchors", "region")):
                raise ValueError("Manifest disagrees with current geometry or approvals")
            labels(sheet, ("source_sha256",))
            if len(bytes.fromhex(sheet["source_sha256"])) != 32:
                raise ValueError("Missing source hash")
        geometry[key] = sheet["region"], sheet["anchors"]
        if not (sheet["approved"] or sheet.get("fixed")):
            free.append(key)
    if not free:
        raise ValueError("All placements are fixed")

    ids, seen, roles, families = set(), {}, {}, defaultdict(set)
    rows, duplicates, excluded = [], {}, {}
    pick_roles = {}
    for row in doc["observations"]:
        labels(row, ("id",))
        identifier = row["id"]
        if identifier in ids:
            raise ValueError("Repeated record ID")
        ids.add(identifier)
        role = row["role"]
        if role == "excluded":
            labels(row, ("reason",))
            excluded[identifier] = row["reason"]
            continue
        labels(row, GROUPS + ("basis", "uncertainty"))
        if role not in ("fit", "selection", "evaluation") or type(row["exposed"]) is not bool:
            raise ValueError("Invalid role or unknown prior exposure")
        if not positive(row["sigma_m"], 1e6) or row["sigma_m"] < 1e-6:
            raise ValueError("Require documented, positive finite sigma_m")
        for field in GROUPS[:-1]:
            group = field, row[field]
            if roles.setdefault(group, role) != role:
                raise ValueError(f"Split {field} across roles")
        families[row["family"]].add(role)
        key = row["key"]
        left = Endpoint(key, geometry[key][0], row["uv"])
        if "seam" in row or "equation" in row:
            raise ValueError("Reserved internal fields")
        if "peer" in row:
            if "target_m" in row:
                raise ValueError("Ambiguous absolute and relative measurement")
            peer = row["peer"]
            right = Endpoint(peer, geometry[peer][0], row["peer_uv"])
            row["seam"] = Seam(left, right, row.get("line_uv"))
            identity = row["seam"].identity
        else:
            if "line_uv" in row or "peer_uv" in row:
                raise ValueError("A relative line requires a peer")
            if role == "fit" and row.get("independent") is not True:
                raise ValueError("Absolute fit control requires independent geographic justification")
            target = point(row["target_m"])
            if max(map(abs, target)) > 1e7:
                raise ValueError("Invalid grid target")
            identity = left, target
        for pick in row["seam"].endpoints if "peer" in row else (left,):
            if pick_roles.setdefault(pick, role) != role:
                raise ValueError("Split identical pick across roles")
        if identity in seen:
            first = seen[identity]
            if any(first[k] != row[k] for k in GROUPS + ("role", "sigma_m", "exposed")):
                raise ValueError("Conflicting metadata for duplicate measurement")
            duplicates[identifier] = first["id"]
            continue
        seen[identity] = row
        if role == "fit":
            if key not in free and row.get("peer") not in free:
                raise ValueError("Fixed-only observations cannot constrain a fit")
            if any(r["feature"] == row["feature"] and r["role"] == role for r in rows):
                raise ValueError("Choose one independent contrast per physical fit feature")
        rows.append(row)
    return geometry, free, rows, duplicates, excluded, {k: sorted(v) for k, v in families.items() if len(v) > 1}


def components(free, fit):
    """Fixed vertices are boundary conditions, not paths between unknowns."""
    unseen = set(free)
    while unseen:
        group = {min(unseen)}
        previous = 0
        while previous != len(group):
            previous = len(group)
            for row in fit:
                edge = {row["key"], row.get("peer")} & unseen
                if group & edge:
                    group.update(edge)
        unseen -= group
        yield sorted(group)


def equations(row, before, free):
    # source correction minus peer correction equals target minus source.
    incidence = [int(k == row["key"]) - int(k == row.get("peer")) for k in free]
    design = np.kron(incidence, np.eye(2))
    if before["metric"] == "normal_only":
        return np.array([before["unit_normal_en"]]) @ design, np.array([before["signed_normal"]["m"]])
    return design, np.array([before["east"]["m"], before["north"]["m"]])


def solve(free, fit, bound, relative_scale=1, influence=None):
    counts = Counter((field, r[field]) for r in fit for field in GROUPS)
    matrices, values, weights = [], [], {}
    for r in fit:
        size = max(counts[field, r[field]] for field in GROUPS)
        multiplier = relative_scale if "peer" in r else 1
        factor = influence[r["id"]] if influence is not None else 1
        scale = multiplier * math.sqrt(factor / size) / r["sigma_m"]
        weights[r["id"]] = scale ** 2
        a, b = r["equation"]
        matrices.append(a * scale)
        values.append(b * scale)
    n = 2 * len(free)
    a = np.vstack(matrices) if fit else np.zeros((0, n))
    b = np.concatenate(values) if fit else np.zeros(0)
    u, s, vt = np.linalg.svd(a, full_matrices=len(a) < n)
    rank = int(np.sum(s > (s[0] if len(s) else 0) * max(a.shape) * np.finfo(float).eps))
    condition = float(s[0] / s[-1]) if rank == n else None
    reasons, groups = [], []
    for keys in components(free, fit):
        members = [r for r in fit if r["key"] in keys or r.get("peer") in keys]
        absolute = [r for r in members if "peer" not in r]
        columns = [2 * free.index(k) + axis for k in keys for axis in (0, 1)]
        local = a[:, columns]
        drift = local.reshape(len(a), len(keys), 2).sum(axis=1)
        blocks = sorted({r["block"] for r in absolute})
        targets = {tuple(r["target_m"]) for r in absolute}
        groups.append({"keys": keys, "absolute_blocks": blocks,
                       "absolute_families": sorted({r["family"] for r in absolute}),
                       "rank": int(np.linalg.matrix_rank(local)) if len(a) else 0,
                       "common_drift_dof": 2 - int(np.linalg.matrix_rank(drift)) if len(a) else 2})
        if len(blocks) < 2 or len(targets) < 2:
            reasons.append("Insufficient absolute evidence in " + ", ".join(keys))
    if rank < n:
        reasons.append("Rank deficient")
    elif condition > 1e6 or 1 / s[-1] > bound:
        reasons.append("Weak direction or relative scale")
    shifts = None
    if rank == n:
        x = vt.T @ ((u.T @ b) / s)
        if np.max(np.linalg.norm(x.reshape(-1, 2), axis=1)) > bound:
            reasons.append("Shift exceeds manifest bound")
        elif not reasons:
            shifts = dict(zip(free, x.reshape(-1, 2).tolist()))
    return {"columns": free, "rank": rank, "parameters": n, "condition": condition,
            "unit_response_m": float(1 / s[-1]) if rank == n else None,
            "singular_values": s.tolist(), "null_directions": vt[rank:].tolist(),
            "weakest_direction": vt[-1].tolist(), "components": groups, "weights": weights,
            "deferred": reasons, "shifts_en_m": shifts}


def robust_check(free, fit, bound, shifts):
    """Illustrative Huber sensitivity only. Never selects the proposal."""
    for step in range(20):
        x = np.array([shifts[k] for k in free]).ravel()
        influence = {}
        for row in fit:
            design, rhs = row["equation"]
            z = np.linalg.norm(design @ x - rhs) / row["sigma_m"]
            influence[row["id"]] = float(1.5 / z) if z > 1.5 else 1.0
        trial = solve(free, fit, bound, influence=influence)
        updated = trial["shifts_en_m"]
        converged = updated is not None and max(math.dist(updated[k], shifts[k]) for k in free) < 1e-8
        if updated is None or converged:
            break
        shifts = updated
    return {"iterations": step + 1, "converged": converged, "last_factors": influence,
            "deferred": trial["deferred"], "shifts_en_m": updated if converged else None}


def sensitivity(free, fit, bound, shifts):
    tests = []
    for field in ("id", "block", "street", "family"):
        for label in sorted({row[field] for row in fit}):
            subset = [row for row in fit if row[field] != label]
            tests.append(({"remove": field, "value": label}, solve(free, subset, bound)))
    for scale in (0.5, 2):
        tests.append(({"relative_row_scale": scale}, solve(free, fit, bound, scale)))
    result = []
    for test, trial in tests:
        proposal = trial["shifts_en_m"]
        changes = None if not proposal else {
            k: math.dist(shifts[k], proposal[k]) for k in free
        }
        result.append({**test, "rank": trial["rank"], "deferred": trial["deferred"],
                       "shifts_en_m": proposal, "change_m": changes})
    return result


def experiment(raw, expected_sha256, current):
    """Verify frozen bytes before parsing. No model choice or refit after scoring."""
    if network.is_network_enabled():
        raise ValueError("Set PROJ_NETWORK=OFF")
    if len(raw) > 262144 or sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("Oversize or changed manifest")
    try:
        doc = json.loads(raw)
        geometry, free, rows, duplicates, excluded, shared = prepare(doc, current)
    except (KeyError, TypeError, AttributeError, OverflowError, RecursionError) as exc:
        raise ValueError(f"Malformed or unknown manifest field or placement: {exc}") from exc
    fit = [r for r in rows if r["role"] == "fit"]
    for row in fit:
        row["equation"] = equations(row, measure(row, geometry), free)
    bound = doc["max_shift_m"]
    solution = solve(free, fit, bound)
    report = {"ok": True, "experiment": doc["experiment"], "manifest_sha256": expected_sha256,
              "synthetic": doc["synthetic"], "fixed": sorted(set(geometry) - set(free)),
              "duplicates": duplicates, "excluded": excluded, "shared_families": shared,
              "solution": solution, "sensitivity": [], "measurements": {}, "summary": {}}
    shifts = solution["shifts_en_m"]
    if shifts is None:
        return report
    report["sensitivity"] = sensitivity(free, fit, bound, shifts)
    report["huber_check"] = robust_check(free, fit, bound, shifts)
    proposal = geometry.copy()
    report["encoding_max_m"] = {}
    for key, shift in shifts.items():
        region, anchors = geometry[key]
        updated, error = translated(anchors, shift)
        proposal[key] = region, updated
        report["encoding_max_m"][key] = error
    report["proposal"] = proposal
    report["proposal_sha256"] = sha256(json.dumps(proposal, sort_keys=True).encode()).hexdigest()
    groups = defaultdict(dict)
    for row in rows:
        before, after = measure(row, geometry), measure(row, proposal)
        kind = "relative" if "peer" in row else "absolute"
        role = row["role"]
        exploratory = row["exposed"] or row["family"] in shared
        group = role + ("/exploratory" if exploratory else "") + "/" + kind
        identifier = row["id"]
        groups[group][identifier] = (before, after)
        report["measurements"][identifier] = {
            "group": group, "before": before, "after": after, **compare_measurement(after, before)}
    for group, pairs in groups.items():
        before = {k: v[0] for k, v in pairs.items()}
        after = {k: v[1] for k, v in pairs.items()}
        report["summary"][group] = {"before": summarize(before), "after": summarize(after, before)}
    report["absolute_regressions"] = [i for i, v in report["measurements"].items()
                                     if v["group"].endswith("/absolute") and v["outcome"] == "worsened"]
    return report


def run_manifest(path, digest, read):
    with path.open("rb") as source:
        raw = source.read(262145)
    baseline = read("data/baseline-1901.json")
    regions = {s["id"] + ":" + s.get("part", ""): s.get("r", "full") for s in baseline["sheets"]}
    locks = {a["key"] for a in read("data/approved-anchors.json")["approvals"]}
    current = {e["key"]: {"approved": e["key"] in locks, "anchors": e["currentAnchors"],
                          "region": regions[e["key"]]} for e in read("data/placement-tracker.json")["entries"]}
    return experiment(raw, digest, current)


def print_fit(report):
    solution = report["solution"]
    print(report["experiment"], "| diagnostic only | rank", solution["rank"], "/", solution["parameters"])
    for reason in solution["deferred"]:
        print("Deferred |", reason)
    for key, shift in (solution["shifts_en_m"] or {}).items():
        print(key, f"east {shift[0]:.6f}, north {shift[1]:.6f} m")
    for group, scores in report["summary"].items():
        for metric, after in scores["after"].items():
            before = scores["before"][metric]
            print(group, metric, f"RMSE {before['rmse']['m']:.6f} -> {after['rmse']['m']:.6f} m",
                  f"| {after['changes_vs_original']['worsened']} worse")
