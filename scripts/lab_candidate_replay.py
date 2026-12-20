"""Integrate indexed historical controls, seams and clipping for one placement."""

from functools import cache
import re

from pyproj import network

from lab_alignment import point
from lab_candidate import compare_measurement, evaluate_controls, outcomes, recommendation, summarize
from lab_clipping import footprint
from lab_coordinates import viewer_web
from lab_seam_replay import EAST_REPORTS, acquisition_region, pair_report, placement_context
from lab_seams import Endpoint, Seam, measure_seam, observed_visibility, validate_key
from shapely import Point

CONTROL = re.compile(r"/entries/(\d+)/observations/(\d+)\Z")
LINEAGE = "Iowa Parcels 2017 / ArcGIS FeatureServer layer 0"
ROLE_MAP = {"fit": "fit", "selection": "selection", "holdout": "evaluation", "evaluation": "evaluation"}
RELATIONSHIPS = {"relative_seam", "index_neighbor_lead", "historical_network_seam",
                 "geometric_contact_cluster", "clipping_observation"}


def archived_entry(read, index, key, baseline, region):
    path = index.history.get(key, {}).get("report")
    if path not in EAST_REPORTS:
        return None, path, "No verified absolute-control adapter for the selected historical report"
    doc = read(path)
    entry, = (e for e in doc["entries"] if e["key"] == key)
    if (doc["baseline"] != baseline or acquisition_region(entry, key) != region
            or "unrotated requested image" not in doc["method"]
            or not doc["sources"]["east"]["parcelQuery"].split("?")[0].endswith(
                "/Iowa_Parcels_2017/FeatureServer/0/query")
            or doc["sources"]["east"]["crs"] != 4326):
        return None, path, "Archived baseline, crop or parcel coordinate contract does not match"
    return entry, path, None


def absolute_records(records, entry, path, sheet):
    controls, unsupported = [], []
    for record in records:
        if record["category"] != "geographic_control":
            continue
        for origin in record["provenance"]:
            loc = CONTROL.fullmatch(origin["record"])
            try:
                if (entry is None or record["unresolved"] or record["keys"] != [sheet["key"]]
                        or path != origin["path"] or not loc):
                    raise ValueError("No verified geographic control adapter for this source or identity")
                archived = entry["observations"][int(loc[2])]
                if {k: v for k, v in archived.items() if k not in ("role", "status")} != record["data"]:
                    raise ValueError("Indexed observation differs from its archive")
                lon, lat = point(archived["lonLat"])
                if abs(lon) > 180 or abs(lat) > 85.051129:
                    raise ValueError("Invalid saved longitude/latitude")
                endpoint = Endpoint(sheet["key"], sheet["region"], archived["uv"])
                visible = observed_visibility(endpoint, sheet)
                exception = sheet["display_exception"]
                layers = exception["layers"] if exception else {}
                revised = layers.get("sheet47")
                visible["inside_revised_static_mask"] = (
                    footprint(revised["mask_uv"]).covers(Point(endpoint.uv))
                    if revised and revised["region"] == endpoint.region else None
                )
                controls.append({
                    "id": path + "#" + origin["record"], "feature": archived["feature"],
                    "role": ROLE_MAP[archived["role"]], "archived_role": archived["role"],
                    "uv": endpoint.uv, "lon_lat": (lon, lat), "parcel": archived.get("parcelOID"),
                    "picking_uncertainty_m": archived.get("uncertainty_m"),
                    "lineage": LINEAGE, "provenance": origin, "visibility": visible,
                    "archive_index": int(loc[2]),
                })
            except (ValueError, KeyError, TypeError, IndexError) as exc:
                unsupported.append({"provenance": origin, "reason": str(exc)})
    return controls, unsupported


def model_states(sheet, baseline, entry, path):
    states = {name: {"anchors": anchors, "source": source} for name, anchors, source in (
        ("original", baseline["a"], "frozen baseline"),
        ("current", sheet["anchors"], "viewer-checked tracker"),
    )}
    issues = []
    if entry is not None:
        for name, model in entry.get("models", {}).items():
            anchors = model.get("anchors")
            if anchors is None or (name == "original" and anchors != entry.get("anchorBefore")):
                issues.append({"state": name, "reason": "Absent or inconsistent archived anchors"})
                continue
            try:
                viewer_web(anchors, (0.5, 0.5))
            except (ValueError, TypeError) as exc:
                issues.append({"state": name, "reason": str(exc)})
                continue
            if name == "original" and anchors == states["original"]["anchors"]:
                continue
            label = "archived_original" if name == "original" else name
            states[label] = {"anchors": anchors, "source": path, "archive_model": name}
    return states, issues


def absolute_archive_comparison(result, states, entry):
    """Compare separately after the geographic measurements are computed."""
    if entry is None:
        return {}
    comparisons = {}
    for name, state in states.items():
        recorded = state.get("archive_model") or (
            "original" if name == "original" and state["anchors"] == entry.get("anchorBefore") else None
        )
        if recorded not in entry.get("models", {}):
            continue
        model = entry["models"][recorded]
        scores = result["summary"][name]
        comparisons[name] = {}
        for role, label in (("fit", "fitRMSE_m"), ("selection", "selectionRMSE_m"),
                            ("evaluation", "holdoutRMSE_m")):
            expected = sum(ROLE_MAP.get(row["role"]) == role for row in entry["observations"])
            if scores[role] and scores[role]["count"] == expected and label in model:
                value, saved = scores[role]["rmse"]["m"], model[label]
                comparisons[name][role] = {"calculated_m": value, "archived_m": saved, "difference_m": value - saved}
        for row in result["measurements"]:
            saved_errors = model.get("errors_m", [])
            if row["archive_index"] < len(saved_errors):
                saved = saved_errors[row["archive_index"]]
                row.setdefault("archive_comparison", {})[name] = {
                    "archived_m": saved, "difference_m": row["results"][name]["distance"]["m"] - saved,
                }
    return comparisons


def neighbor_leads(records, key):
    peers, context, ambiguous = set(), [], []
    for row in records:
        if row["category"] not in RELATIONSHIPS:
            continue
        if row["unresolved"] or key not in row["keys"]:
            ambiguous.append({"category": row["category"], "keys": row["keys"],
                              "unresolved": row["unresolved"], "provenance": row["provenance"]})
        elif row["category"] in {"relative_seam", "index_neighbor_lead", "historical_network_seam"}:
            if len(row["keys"]) == 2:
                peers.update(k for k in row["keys"] if k != key)
            else:
                ambiguous.append({"category": row["category"], "keys": row["keys"],
                                  "reason": "This record does not identify one exact neighboring placement",
                                  "provenance": row["provenance"]})
        else:
            context.append({"category": row["category"], "members": row["keys"], "provenance": row["provenance"]})
    return sorted(peers), context, ambiguous


def evaluate_pair(read, index, key, peer, states):
    # Phase 5D supplies unique definitions, archived snapshots and clipping checks.
    pair = pair_report(read, index, (key, peer))
    neighbor = pair["placements"][peer]
    subject = pair["placements"][key]
    pair["neighbor_reliability"] = {
        "key": peer, "tracker_status": neighbor["tracker_status"],
        "fixed_in_all_evaluated_states": True, "approved_lock": neighbor["approved_lock"],
        "geometry_status": ("protected visual approval" if neighbor["approved_lock"]
                            else "unapproved current geometry"),
        "measurement_basis": "approximate saved same-feature picks" if pair["observations"] else "unmeasured lead",
        "absolute_survey_control": None,
    }
    for row in pair["observations"]:
        ends = {e["key"]: Endpoint(e["key"], e["region"], e["uv"]) for e in row["endpoints"]}
        target = row["line_reference"] or peer
        source = key if target == peer else peer
        seam = Seam(ends[source], ends[target], row["target_line_uv"])
        row["originating"] = any(origin["recorded_direction"][0] == key for origin in row["occurrences"])
        row["candidate_results"] = {}
        if row["current"] is None:
            continue
        fixed_peer = (neighbor["region"], neighbor["anchors"])
        for name, state in states.items():
            geometry = {key: (subject["region"], state["anchors"]), peer: fixed_peer}
            row["candidate_results"][name] = measure_seam(seam, geometry, (key, peer))
        original = row["candidate_results"]["original"]
        row["candidate_changes_vs_original"] = {
            name: compare_measurement(result, original)
            for name, result in row["candidate_results"].items() if name != "original"
        }
    return pair


def seam_summary(pairs, states):
    groups = {"all": {}, "originating": {}, "incoming_only": {}}
    for pair in pairs.values():
        for row in pair["observations"]:
            if row["candidate_results"]:
                identifier = row["occurrences"][0]["id"]
                groups["all"][identifier] = row
                groups["originating" if row["originating"] else "incoming_only"][identifier] = row
    summary = {}
    for scope, rows in groups.items():
        originals = {identifier: row["candidate_results"]["original"] for identifier, row in rows.items()}
        summary[scope] = {
            name: {
                "metrics": summarize({identifier: row["candidate_results"][name] for identifier, row in rows.items()},
                                     originals if name != "original" else None),
                "changes_vs_original": (None if name == "original" else outcomes(
                    row["candidate_changes_vs_original"][name] for row in rows.values())),
            } for name in states
        }
    return summary


def placement_records(index, key):
    return [row for row in index.records.values() if key in row["keys"]
               or any(key in ref["candidates"] for ref in row["unresolved"])]


def evaluate_absolute(read, index, sheet, baseline_sheet, baseline_commit, records):
    key = sheet["key"]
    entry, path, issue = archived_entry(read, index, key, baseline_commit, sheet["region"])
    states, state_issues = model_states(sheet, baseline_sheet, entry, path)
    controls, unsupported = absolute_records(records, entry, path, sheet)
    absolute = evaluate_controls(controls, states)
    absolute["archive_comparison"] = absolute_archive_comparison(absolute, states, entry)
    return absolute, states, path, issue, state_issues + unsupported


def candidate_report(read, index, key):
    if network.is_network_enabled():
        raise ValueError("Set PROJ_NETWORK=OFF before running the offline candidate diagnostic")
    validate_key(key)
    if key not in index.current:
        raise ValueError(f"Unknown exact placement key {key!r}")
    read = cache(read)
    baseline = read("data/baseline-1901.json")
    sheets = {s["id"] + ":" + s.get("part", ""): s for s in baseline["sheets"]}
    locks = {row["key"]: row for row in read("data/approved-anchors.json")["approvals"]}
    sheet = placement_context(read, index, sheets, locks, key)
    records = placement_records(index, key)
    absolute, states, path, issue, unsupported = evaluate_absolute(
        read, index, sheet, sheets[key], baseline["source"]["commit"], records,
    )
    peers, contextual, ambiguous = neighbor_leads(records, key)
    pairs = {peer: evaluate_pair(read, index, key, peer, states) for peer in peers}
    relative = seam_summary(pairs, states)
    decisions = {}
    for name in states:
        if name in ("original", "current", "archived_original"):
            continue
        decisions[name] = recommendation(
            absolute["summary"]["original"], absolute["summary"][name],
            seam_changes=relative["all"][name]["changes_vs_original"],
            unresolved_boundaries=True,  # Archived picks cannot certify the full perimeter.
            shared_reference=any(row["lineage"] == LINEAGE for row in absolute["measurements"]),
            protected=sheet["approved_lock"],
            parcel_changes=absolute["by_parcel_changes"][name]["evaluation"],
        )
    return {
        "ok": True, "placement": sheet, "states": states, "grid_crs": "EPSG:26915",
        "absolute": absolute,
        "relative": {
            "neighbor_anchor_basis": "current anchors fixed across all evaluated states",
            "role": "historical exploratory, unpartitioned",
            "summary": relative, "pairs": pairs,
            "historical_contact_and_render_context": contextual,
            "ambiguous_relationships": ambiguous,
            "missing": ([] if peers else ["No exact recorded outward neighbor ties or pair leads"])
                       + ["Complete outward boundary support is unverified"],
        },
        "diagnosis": decisions, "archived_control_report": path,
        "missing": ([issue] if issue else [])
                   + [f"No supported {role} controls" for role, value in absolute["support"]["roles"].items()
                      if value is None],
        "unsupported": unsupported,
        "rendered_visibility": None, "historical_structure_preservation": None,
        "verified_geographic_continuity": None,
        "limitations": [
            "All historical holdouts and seams are exposed exploratory evidence.",
            "Parcel repeats and one parcel fabric can share bias. UV hulls only describe sampled support.",
            "Approval fixes a neighbor's geometry and does not establish survey accuracy.",
            "A diagnostic label grants no authority to change or approve a placement.",
        ],
    }


def print_candidate(report):
    placement = report["placement"]
    print(f"{placement['key']} | {placement['tracker_status']} | EPSG:26915 | historical exploratory")
    print("Absolute geographic RMSE (m / ft)")
    for state, roles in report["absolute"]["summary"].items():
        text = ", ".join(
            f"{role} {row['rmse']['m']:.3f} / {row['rmse']['ft']:.3f} ({row['count']})"
            if row else f"{role} unavailable" for role, row in roles.items()
        )
        print(f"  {state} | {text}")
    relative = report["relative"]
    print(f"Relative seams | {len(relative['pairs'])} exact pair leads | current neighbors fixed")
    for state, result in relative["summary"]["all"].items():
        metrics = ", ".join(f"{kind} RMSE {row['rmse']['m']:.3f} m ({row['count']})"
                            for kind, row in result["metrics"].items()) or "no supported ties"
        counts = result["changes_vs_original"]
        changes = (f" | {counts['improved']} improved, {counts['worsened']} worsened, {counts['unchanged']} unchanged"
                   if counts is not None and result["metrics"] else "")
        print(f"  {state} | {metrics}{changes}")
        originating = relative["summary"]["originating"][state]["changes_vs_original"]
        if changes and relative["summary"]["incoming_only"][state]["metrics"]:
            print(f"    originating only | {originating['improved']} improved, "
                  f"{originating['worsened']} worsened, {originating['unchanged']} unchanged")
    for state, item in report["diagnosis"].items():
        print(f"{state} | {item['label']} | " + ", ".join(key.replace("_", " ") for key in item["findings"]))
    for gap in report["missing"] + relative["missing"]:
        print(f"Unavailable | {gap}")
    for peer, pair in relative["pairs"].items():
        if pair["missing"] or pair["unsupported"]:
            print(f"{peer} | {len(pair['missing'])} missing, {len(pair['unsupported'])} unsupported")
    if n := len(relative["ambiguous_relationships"]):
        print(f"Ambiguous relationships | {n}; see JSON for provenance")
