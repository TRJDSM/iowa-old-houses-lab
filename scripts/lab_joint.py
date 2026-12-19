"""Read-only comparison of saved neighboring states with current external geometry."""

from functools import cache
from itertools import combinations, product
from math import prod

from lab_candidate import compare_measurement, difference, summarize
from lab_candidate_replay import candidate_report
from lab_seam_replay import EAST_REPORTS, pair_report
from lab_seams import Endpoint, Seam, geometric_contact, measure_seam


def distinct_states(report):
    """Current is always first. Preserve the original label when it is current."""
    states = report["states"]
    current = states["current"]["anchors"]
    first = "original" if current == states["original"]["anchors"] else "current"
    choices = {first: current}
    if not report["placement"]["approved_lock"]:
        for name in ("original", "translation", "rigid", "similarity"):
            if name in states and states[name]["anchors"] not in choices.values():
                choices[name] = states[name]["anchors"]
    return choices


def pareto(rows):
    """Use fixed precision for a transitive partial order at grid roundoff."""
    vectors = [tuple(round(v, 8) for v in row["objectives_m"].values()) for row in rows]
    for row, vector in zip(rows, vectors):
        row["dominated_by"] = [
            other["id"] for other, values in zip(rows, vectors)
            if values != vector and all(x <= y for x, y in zip(values, vector))
        ]
    return [row["id"] for row in rows if not row["dominated_by"]]


def seam_catalog(pairs):
    definitions, boundaries = {}, []
    for order, pair in sorted(pairs.items()):
        boundaries.append({k: pair[k] for k in ("order", "observation_counts", "relationships",
                                               "missing", "unsupported")})
        for row in pair["observations"]:
            if row["current"] is None:
                continue
            ends = {e["key"]: Endpoint(**e) for e in row["endpoints"]}
            target = row["line_reference"] or order[1]
            source, = set(order) - {target}
            seam = Seam(ends[source], ends[target], row["target_line_uv"])
            origins = [{k: v for k, v in o.items() if k != "archive"} for o in row["occurrences"]]
            identifier = origins[0]["id"]
            definitions[identifier] = (order, seam, {**{k: row[k] for k in (
                "id", "endpoints", "target_line_uv", "line_reference", "visibility")},
                "order": order, "occurrences": origins})
    return definitions, boundaries


def unsupported_contacts(read, index, placements, definitions):
    """Static contact can identify an evidence gap but never supplies a tie."""
    masks = {s["id"] + ":" + s.get("part", ""): s.get("k")
             for s in read("data/baseline-1901.json")["sheets"]}
    measured = {frozenset(order) for order, _, _ in definitions.values()}
    gaps = []
    for key, place in placements.items():
        for peer, entry in sorted(index.current.items()):
            if peer == key or (peer in placements and peer < key) or frozenset((key, peer)) in measured:
                continue
            contact = geometric_contact(place["placement"], {
                "anchors": entry["currentAnchors"], "mask_uv": masks[peer]})
            if contact is None or contact["intersects"]:
                gaps.append({"order": [key, peer], "current_contact": contact,
                             "status": entry["status"], "supported_ties": 0})
    return gaps


def joint_report(read, index, keys):
    if index.selected is not None:
        raise ValueError("Joint replay requires the full evidence index")
    if not 2 <= len(keys) <= 6 or len(set(keys)) != len(keys):
        raise ValueError("Choose two to six distinct exact placement keys")
    if any("error" in info for info in index.files.values()):
        raise ValueError("Resolve evidence index errors before joint replay")
    read = cache(read)
    reports = {key: candidate_report(read, index, key) for key in keys}
    choices = {k: distinct_states(report) for k, report in reports.items()}
    count = prod(map(len, choices.values()))
    if count > 256:
        raise ValueError("More than 256 combinations. Reduce the cluster")
    pairs, external, placements = {}, {}, {}
    for key, report in reports.items():
        relative = report["relative"]
        placements[key] = {k: report[k] for k in ("placement", "absolute", "states", "unsupported",
                                                  "missing", "archived_control_report")}
        placements[key].update(choices=list(choices[key]), ambiguous=relative["ambiguous_relationships"],
                               context=relative["historical_contact_and_render_context"])
        path = report["archived_control_report"]
        if path in EAST_REPORTS:
            entry, = (e for e in read(path)["entries"] if e["key"] == key)
            placements[key]["historical_cautions"] = {
                field: entry.get(field) for field in ("decision", "seamMethod", "limitations")}
        for peer, pair in relative["pairs"].items():
            if (peer, key) not in pairs:
                pairs[key, peer] = pair
            if peer not in choices:
                external[peer] = pair["placements"][peer]
    for a, b in combinations(keys, 2):
        if (a, b) not in pairs and (b, a) not in pairs:
            pairs[a, b] = pair_report(read, index, (a, b))

    definitions, boundaries = seam_catalog(pairs)
    if count * len(definitions) > 20000:
        raise ValueError("More than 20000 joint seam evaluations. Reduce the cluster")
    scopes = {"internal": [], "outward": []}
    for identifier, (order, _, info) in definitions.items():
        scope = "internal" if order[1] in choices else "outward"
        info["scope"] = scope
        scopes[scope].append(identifier)

    rows = []
    for number, names in enumerate(product(*choices.values())):
        selected = dict(zip(keys, names))
        geometry = {k: (p["region"], p["anchors"]) for k, p in external.items()}
        objectives, absolute_changes, summaries = {}, {}, {}
        for key, name in selected.items():
            place = placements[key]
            geometry[key] = place["placement"]["region"], choices[key][name]
            scores = place["absolute"]
            evaluation = scores["summary"][name]["evaluation"]
            if evaluation:
                objectives[key + "/evaluation"] = evaluation["rmse"]["m"]
            absolute_changes[key] = {
                obs["id"]: compare_measurement(obs["results"][name], obs["results"]["current"])
                for obs in scores["measurements"]
            }

        measured = {i: measure_seam(seam, geometry, order) for i, (order, seam, _) in definitions.items()}
        if not rows:
            unchanged = measured
        for scope, ids in scopes.items():
            summaries[scope] = summarize({i: measured[i] for i in ids}, unchanged)
            for metric, stats in summaries[scope].items():
                objectives[scope + "/" + metric] = stats["rmse"]["m"]
        baseline = rows[0]["objectives_m"] if rows else objectives
        changes = {k: difference(v, baseline[k]) for k, v in objectives.items()}
        seam_changes = {i: compare_measurement(value, unchanged[i]) for i, value in measured.items()}
        rows.append({
            "id": number, "states": selected, "objectives_m": objectives, "delta_m": changes,
            "multiple_gains": sum(v < 0 for v in changes.values()) >= 2,
            "objective_regressions": [k for k, v in changes.items() if v > 0],
            "absolute_changes": absolute_changes, "seams": measured, "seam_changes": seam_changes,
            "absolute_regressions": [i for group in absolute_changes.values()
                                     for i, v in group.items() if v["outcome"] == "worsened"],
            "seam_regressions": [i for i, v in seam_changes.items() if v["outcome"] == "worsened"],
            **summaries,
        })
    return {
        "ok": True, "grid_crs": "EPSG:26915", "unchanged": 0, "placements": placements,
        "saved_sha256": {p: index.files[p]["sha256"] for p in sorted(EAST_REPORTS) if p in index.files},
        "unsupported_contacts": unsupported_contacts(read, index, placements, definitions),
        "fixed_external": external, "boundaries": boundaries, "supported": scopes,
        "definitions": {i: info for i, (_, _, info) in definitions.items()},
        "pareto": pareto(rows), "combinations": rows,
        "limitations": [
            "Exploratory historical checks share parcel registration. Unpartitioned ties can share linework.",
            "Unmeasured perimeter segments, PBX, structure coverage and rendered continuity are unknown.",
            "Ordinary static mask exclusions remain in the geometric comparison.",
            "Objective dominance does not imply local dominance, geographic accuracy or approval.",
        ],
    }


def print_joint(report):
    rows = report["combinations"]
    print(f"{len(rows)} states | unchanged #0 | exploratory RMSE in grid metres")
    for key, place in report["placements"].items():
        print(key, place["placement"]["tracker_status"], ", ".join(place["choices"]))
    for scope, ids in report["supported"].items():
        excluded = sum(any(not v["inside_ordinary_static_mask"]
                           for v in report["definitions"][i]["visibility"].values()) for i in ids)
        print(f"{scope} | {len(ids)} measurements | {excluded} with static exclusions")
    print("Pareto IDs", report["pareto"], "| dominated", len(rows) - len(report["pareto"]))
    print("Static contact gaps", len(report["unsupported_contacts"]), "| multiple gains",
          sum(row["multiple_gains"] for row in rows))
    print(" / ".join(rows[0]["objectives_m"]))
    for row in rows:
        if row["id"] == 0 or (not row["dominated_by"] and row["id"] in report["pareto"][:12]):
            print(f"#{row['id']}", *row["states"].values(),
                  " / ".join(f"{v:.3f}" for v in row["objectives_m"].values()),
                  f"| worse individual absolute {len(row['absolute_regressions'])}, seams {len(row['seam_regressions'])}")
    print("Incomplete boundary support. See JSON for all tradeoffs, regressions and uncertainty.")
