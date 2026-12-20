"""Use the offline evidence index and explicit archival formats to replay one pair."""

from dataclasses import asdict
from functools import cache
import re
from urllib.parse import urlsplit

from pyproj import network
from shapely import Point

from lab_clipping import LINKED, diagnose, footprint
from lab_coordinates import clockwise
from lab_seams import (
    Endpoint, Seam, geometric_contact, group_observations, measure_seam, observed_visibility,
    summarize_measurements, validate_key,
)

EAST_REPORTS = {"data/controls/east-screen-01.json", "data/controls/east-screen-02.json"}
PLACE_SELECTOR = re.compile(r"/entries/(\d+)/seams/(\d+)\Z")


def acquisition_region(source, key):
    """Verify the saved acquisition used the exact scan and the unrotated IIIF region."""
    url = urlsplit(source.get("source", ""))
    match = re.search(r"([^/]+)/([^/]+)/[^/]+/0/[^/]+$", url.path)
    if (url.scheme != "https" or url.hostname != "tile.loc.gov"
            or not match or match[1].rsplit(":", 2)[-2:] != key.rsplit(":", 1)[0].split(":")):
        raise ValueError(f"Missing or incompatible saved unrotated acquisition for {key}")
    return match[2]


def legacy_observation(read, index, indexed, origin, baseline_commit):
    """Adapt the two reviewed eastern reports, including their saved 10-pixel line rule."""
    path, selector = origin["path"], origin["record"]
    match = PLACE_SELECTOR.fullmatch(selector)
    if path not in EAST_REPORTS or match is None:
        raise ValueError("No verified projection adapter for this archived measurement format")
    report = read(path)
    if report["baseline"] != baseline_commit:
        raise ValueError("Archived report and current lab baseline differ")
    entry = report["entries"][int(match[1])]
    row = entry["seams"][int(match[2])]
    if row != indexed["data"] or set(indexed["keys"]) != {entry["key"], row["neighbor"]}:
        raise ValueError("Indexed tie and saved report entry differ")
    source = Endpoint(entry["key"], acquisition_region(entry, entry["key"]), row["uv"])
    peer = index.history.get(row["neighbor"], {})
    target = Endpoint(row["neighbor"], acquisition_region(peer, row["neighbor"]), row["neighborUV"])
    if row["kind"] == "point":
        second = None
    elif row["kind"] in ("horizontal", "vertical"):
        rotation = row.get("neighborRotationCW")
        size = peer.get("sourcePixels")
        if rotation not in (0, 90, 180, 270) or not size or min(size) <= 0:
            raise ValueError("Normal-only tie has no verified display orientation or raster dimensions")
        turns = rotation // 90
        width, height = size[::-1] if turns % 2 else size
        delta = (10 / 810, 0) if row["kind"] == "horizontal" else (0, 10 / round(810 * height / width))
        second = clockwise(clockwise(target.uv, turns) + delta, -turns).tolist()
    else:
        raise ValueError(f"Unsupported archived measurement kind {row['kind']!r}")
    if entry["models"].get("original", {}).get("anchors") != entry["anchorBefore"]:
        raise ValueError("Archived original anchors disagree within the report")
    return Seam(source, target, second), entry, row


def placement_context(read, index, sheets, approvals, key, clip=None):
    entry = index.current[key]
    if clip is None:
        clip = diagnose(read, (sheets, {}, {}), entry)
    exception = clip["display_exception"]
    return {
        "key": key,
        "anchors": entry["currentAnchors"],
        "region": clip["placement_static"]["region"],
        "mask_uv": clip["placement_static"]["mask_uv"],
        "tracker_status": entry["status"],
        "approved_lock": key in approvals,
        "approval_record": approvals.get(key),
        "pending_review": key in index.pending_originals or entry["status"] == "candidate_pending_review",
        "display_exception": exception,
        "unapplied_mask_trial": clip["complementary_trial"],
        "pbx": clip["pbx"],
    }


def visibility(seam, placements):
    result = {}
    for endpoint in (seam.source, seam.target):
        sheet = placements[endpoint.key]
        row = observed_visibility(endpoint, sheet)
        row["historical_source_evidence"] = (
            "approximate saved pick in the source crop" if row["inside_source_crop"]
            else "saved UV extrapolates outside the source crop"
        )
        row["inside_revised_static_mask"] = None
        exception = sheet["display_exception"]
        if exception:
            if endpoint.key == LINKED[0] and exception["layers"]["sheet47"]["region"] == endpoint.region:
                mask = exception["layers"]["sheet47"]["mask_uv"]
                row["inside_revised_static_mask"] = footprint(mask).covers(Point(endpoint.uv))
                row["revised_scope"] = "Sheet 47 margin, PBX disabled"
            else:
                row["revised_scope"] = "linked main and inset use a separate full-source frame"
        result[endpoint.key] = row
    return result


def pair_report(read, index, order, *, summary_only=False, records=None, contexts=None, contact=None):
    """Produce a pair diagnostic from one reusable evidence index and a JSON reader."""
    if network.is_network_enabled():
        raise ValueError("Set PROJ_NETWORK=OFF before running the offline seam diagnostic")
    read = cache(read)
    for key in order:
        validate_key(key)
        if key not in index.current:
            raise ValueError(f"Unknown exact placement key {key!r}")
    if len(set(order)) != 2:
        raise ValueError("Choose two different exact placements")
    baseline = read("data/baseline-1901.json")
    if contexts is None:
        sheets = {s["id"] + ":" + s.get("part", ""): s for s in baseline["sheets"]}
        approvals = {row["key"]: row for row in read("data/approved-anchors.json")["approvals"]}
        contexts = {k: placement_context(read, index, sheets, approvals, k) for k in order}
    placements = {k: contexts[k] for k in order}
    current = {k: (sheet["region"], sheet["anchors"]) for k, sheet in placements.items()}
    context, occurrences, payloads, unsupported = {}, [], {}, []
    for indexed in (index.records.values() if records is None else records):
        if not set(order).issubset(indexed["keys"]) or indexed["unresolved"]:
            continue
        category = indexed["category"]
        if category in ("index_neighbor_lead", "historical_network_seam",
                        "geometric_contact_cluster", "clipping_observation"):
            context.setdefault(category, []).append(indexed["provenance"])
        if category != "relative_seam" or set(indexed["keys"]) != set(order):
            continue
        for origin in indexed["provenance"]:
            record_id = origin["path"] + "#" + origin["record"]
            try:
                seam, entry, row = legacy_observation(read, index, indexed, origin, baseline["source"]["commit"])
            except (ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
                unsupported.append({"provenance": origin, "reason": str(exc)})
                continue
            occurrences.append((seam, {**origin, "id": record_id, "feature": row["feature"]}))
            payloads[record_id] = entry, row

    groups = group_observations(occurrences)
    observations, seen, current_rows, trials, trial_current, missing = [], {}, {}, {}, {}, []
    archive_counts = {"matched": 0, "different": 0, "missing_value": 0}
    largest_archive_delta = None
    for group in groups.values():
        for seam, origin in group:
            obs = seen.get(seam.identity)
            if obs is None:
                obs = {
                    "id": origin["feature"], "endpoints": [asdict(e) for e in seam.endpoints],
                    "target_line_uv": seam.target_line_uv,
                    "line_reference": seam.target.key if seam.target_line_uv is not None else None,
                    "occurrences": [], "current": None, "visibility": None,
                }
                seen[seam.identity] = obs
                observations.append(obs)
                try:
                    obs["visibility"] = visibility(seam, placements)
                    obs["current"] = measure_seam(seam, current, order)
                    current_rows[origin["id"]] = obs["current"]
                except ValueError as exc:
                    missing.append({"id": origin["id"], "state": "current", "reason": str(exc)})
            entry, row = payloads[origin["id"]]
            archive = {}
            trial_id = origin["path"] + "#" + seam.source.key
            trial = trials.setdefault(trial_id, {})
            if obs["current"] is not None:
                trial_current.setdefault(trial_id, {}).setdefault(seam.identity, (origin["id"], obs["current"]))
            for name in dict.fromkeys((*entry["models"], *row["errors_m"])):
                model = entry["models"].get(name)
                if model is None:
                    missing.append({"id": origin["id"], "state": name, "reason": "missing archived model anchors"})
                    continue
                historical = {seam.source.key: (seam.source.region, model.get("anchors")),
                              seam.target.key: (seam.target.region, row.get("neighborAnchors"))}
                try:
                    measured = measure_seam(seam, historical, order)
                except ValueError as exc:
                    missing.append({"id": origin["id"], "state": name, "reason": str(exc)})
                    continue
                archived = row["errors_m"].get(name)
                difference = None if archived is None else measured["distance"]["m"] - archived
                matches = None if difference is None else abs(difference) <= 0.000500001
                archive_counts["missing_value" if matches is None else "matched" if matches else "different"] += 1
                if difference is not None:
                    largest_archive_delta = max(largest_archive_delta or 0.0, abs(difference))
                archive[name] = {
                    "measurement": measured, "geometry": historical,
                    "archived_distance_m": archived, "calculated_minus_archived_m": difference,
                    "matches_archived_rounding": matches,
                }
                # A duplicate contributes once when its measurement definition and saved anchors match.
                # Keep separate saved geometry snapshots even if their point coordinates coincide.
                model_rows = trial.setdefault(name, {})
                geometry_key = tuple((key, tuple(map(tuple, historical[key][1]))) for key in order)
                model_rows.setdefault((seam.identity, geometry_key), (origin["id"], measured))
            obs["occurrences"].append({
                **origin, "recorded_direction": [seam.source.key, seam.target.key],
                "source_urls": {
                    seam.source.key: entry["source"],
                    seam.target.key: index.history[seam.target.key]["source"],
                },
                "archive": archive,
            })

    summarized_trials = {}
    current_vs_original = {}
    for trial_id, models in trials.items():
        summarized_trials[trial_id] = {}
        original = {key: value for key, value in models.get("original", {}).values()}
        for name, rows in models.items():
            data = {key: value for key, value in rows.values()}
            summarized_trials[trial_id][name] = summarize_measurements(data, original if name != "original" else None)
        if comparable := trial_current.get(trial_id):
            current_vs_original[trial_id] = summarize_measurements(dict(comparable.values()), original)

    if not observations:
        missing.append({"state": "all", "reason": "No supported saved same-feature measurements for this exact pair"})
    limits = [
        "Relative agreement leaves absolute property alignment unresolved, even at zero seam discrepancy.",
        "Saved picks can share linework and registration. UTM grid scores are exploratory and use continuous viewer interpolation.",
        "The ordinary static mask only tests each picked location. PBX, feature extents, legibility and rendered continuity remain unknown.",
        "An archived normal-only score projects onto the recorded neighbor direction. Reciprocal picks can differ in location or line definition.",
    ]
    return {
        "ok": True, "order": list(order), "grid_crs": "EPSG:26915", "placements": placements,
        "relationships": {
            "historical_index_adjacency": context.get("index_neighbor_lead", []),
            "historical_measured_network": context.get("historical_network_seam", []),
            "historical_contact_clusters": context.get("geometric_contact_cluster", []),
            "current_static_geometric_contact": (geometric_contact(*(placements[key] for key in order))
                                                 if contact is None else contact),
            "saved_render_evidence_leads": context.get("clipping_observation", []),
            "current_rendered_relationship": None,
        },
        "observation_counts": {"recorded_occurrences": len(occurrences), "unique_endpoint_pairs": len(groups),
                               "distinct_measurement_definitions": len(observations),
                               "ordinary_static_exclusions": sum(
                                   obs["visibility"] is not None and any(
                                       not endpoint["inside_ordinary_static_mask"]
                                       for endpoint in obs["visibility"].values()
                                   ) for obs in observations),
                               "recorded_directions": sorted({(seam.source.key, seam.target.key)
                                                              for seam, _ in occurrences})},
        "archive_comparison_counts": archive_counts,
        "maximum_absolute_archive_difference_m": largest_archive_delta,
        "current_summary": summarize_measurements(current_rows),
        "current_vs_archived_original": current_vs_original,
        "historical_summaries": summarized_trials,
        "missing": missing, "unsupported": unsupported, "limitations": limits,
        **({} if summary_only else {"observations": observations}),
    }


def print_pair(report):
    print(" → ".join(report["order"]))
    counts = report["observation_counts"]
    print(f"Relative UTM grid discrepancy | {counts['recorded_occurrences']} archived occurrences, "
          f"{counts['distinct_measurement_definitions']} measurement definitions")
    tests = report["archive_comparison_counts"]
    print(f"Archive rounding | {tests['matched']} match, {tests['different']} differ | "
          f"static mask excludes a pick in {counts['ordinary_static_exclusions']} definitions")
    for k, entry in report["placements"].items():
        lock = "approved lock" if entry["approved_lock"] else "unlocked"
        print(f"{k} | {entry['tracker_status']} | {lock}")
    for trial, models in report["historical_summaries"].items():
        print(trial)
        for name, summary in models.items():
            for metric, values in summary.items():
                worst = values.get("worst_regression_vs_original")
                regression = f" | worst regression +{worst['increase']['m']:.3f} m" if worst else ""
                print(f"  {name} {metric} | RMSE {values['rmse']['m']:.3f} m "
                      f"({values['rmse']['ft']:.3f} ft){regression}")
    for metric, values in report["current_summary"].items():
        print(f"  current {metric} | RMSE {values['rmse']['m']:.3f} m ({values['rmse']['ft']:.3f} ft)")
    for obs in report.get("observations", []):
        excluded = [k for k, v in (obs["visibility"] or {}).items() if not v["inside_ordinary_static_mask"]]
        status = ", ".join(excluded) if excluded else "neither pick"
        if obs["visibility"] is None:
            status = "unknown"
        print(f"{obs['id']} | static mask excludes {status}")
        if current := obs["current"]:
            print(f"  current {current['distance']['m']:.6f} m ({current['distance']['ft']:.3f} ft) | "
                  f"east {current['east']['m']:+.3f} m, north {current['north']['m']:+.3f} m")
        for entry in obs["occurrences"]:
            for state, row in entry["archive"].items():
                value = row["measurement"]["distance"]
                saved = row["archived_distance_m"]
                delta = row["calculated_minus_archived_m"]
                comparison = "" if saved is None else f" | archive {saved:.3f} m, delta {delta:+.6f} m"
                print(f"  {state} {value['m']:.6f} m ({value['ft']:.3f} ft){comparison}")
    for item in report["missing"] + report["unsupported"]:
        print(f"Unavailable | {item['reason']}")
    print("Geometry and static clipping describe separate findings. Rendered continuity remains unknown.")
