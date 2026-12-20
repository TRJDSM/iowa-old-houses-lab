"""Offline collection orchestration and durable diagnostic checkpoints."""

from collections import Counter, defaultdict
from contextlib import contextmanager
import fcntl
from functools import cache
import importlib.metadata
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
import re
import shutil
import subprocess
import sys
import time

from pyproj import network
from shapely import STRtree
from shapely.errors import ShapelyError

from complement_clip import KEY47, KEY49, KEY65, KEY67, Plane, replay47, replay49
from feature_clip import RECORD, REPLAY_VIEWER, examples, measure, recorded
from lab_candidate_replay import RELATIONSHIPS, evaluate_absolute
from lab_clipping import control_entry, diagnose, load_inputs
from lab_evidence import build_index
from lab_geographic_replay import REFERENCE, load_study, replay_geographic
from lab_reference import References
from lab_screen import count_controls, digest, output_path, save_report
from lab_seam_replay import pair_report, placement_context
from lab_seams import footprint_contact, grid_footprint

SCHEMA = 2
ERRORS = (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError,
          ArithmeticError, ShapelyError, subprocess.CalledProcessError)


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read_checkpoint(path):
    return json.loads(path.read_text(encoding="utf-8"))


@contextmanager
def checkpoint(directory, manifest, resume):
    if not resume:
        directory.mkdir(parents=True)
    # Lock the directory inode. A signal or crashed process releases the lock.
    fd = os.open(directory, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("This batch directory has an active writer") from exc
        path = directory / "manifest.json"
        if resume:
            if read_checkpoint(path) != manifest:
                raise ValueError("Batch inputs or exact-key selection changed. Start a new batch directory.")
        else:
            save_report(path, manifest)
        yield
    finally:
        os.close(fd)


def unit(directory, identifier, operation):
    """Commit just one complete work item. Signals leave prior items reusable."""
    path = directory / f"{identifier}.json"
    if path.exists():
        saved = read_checkpoint(path)
        if saved["id"] != identifier or saved["sha256"] != digest(encoded(saved["result"])):
            raise ValueError(f"Invalid checkpoint record {path}")
        return saved["result"], True
    start = time.monotonic()
    result = operation()
    save_report(path, {"id": identifier, "result": result, "sha256": digest(encoded(result)),
                       "seconds": time.monotonic() - start})
    return result, False


def diagnostic(operation):
    try:
        return operation()
    except ERRORS as exc:
        return {"status": "execution_failure", "error": f"{type(exc).__name__}: {exc}"}


def selection_for(entries, keys):
    if len(entries) != 260:
        raise ValueError("Expected 260 unique tracker keys")
    if keys and (len(set(keys)) != len(keys) or set(keys) - entries.keys()):
        raise ValueError("Use distinct exact tracker keys including the part")
    return sorted(keys or entries)


def fingerprint(root, run, inventory, paths):
    def file_hash(path):
        return digest(path.read_bytes()) if path.is_file() else None

    return {
        "revision": run("git", "rev-parse", "HEAD").strip(),
        "files": {p: file_hash(root / p) for p in sorted(paths)},
        "sheet28_study": file_hash(REFERENCE.expanduser()),
        "inventory_metadata": digest(encoded(inventory)),
        "python": sys.version,
        "libraries": {name: importlib.metadata.version(name)
                      for name in ("numpy", "pyproj", "shapely", "pillow")},
        "node": run("node", "--version").strip(),
    }


def evidence_for(records, key):
    exact, unresolved = Counter(), Counter()
    sources = set()
    for row in records:
        counts = exact if key in row["keys"] and not row["unresolved"] else unresolved
        counts[row["category"]] += 1
        sources.update(item["path"] for item in row["provenance"])
    return {"status": ("indexed" if exact else "unresolved_identity" if unresolved else "missing_evidence"),
            "exact": dict(exact), "unresolved": dict(unresolved), "sources": sorted(sources)}


def pair_inputs(records, polygons, selected):
    pairs = defaultdict(list)
    for row in records:
        keys = row["keys"]
        if (len(keys) == 2 and selected.intersection(keys) and not row["unresolved"]
                and row["category"] in RELATIONSHIPS):
            pairs[tuple(keys)].append(row)
    keys = sorted(polygons)
    faces = [polygons[key] for key in keys]
    tree = STRtree(faces)
    for key in sorted(selected & polygons.keys()):
        for i in tree.query(polygons[key], predicate="intersects"):
            if key != keys[i]:
                pairs.setdefault(tuple(sorted((key, keys[i]))), [])
    return pairs


def seam_diagnostic(read, index, keys, contexts, polygons, records):
    contact = (footprint_contact(*(polygons[k] for k in keys))
               if all(k in polygons for k in keys) else None)
    if not records:
        return {"status": "geometric_contact_only", "current_static_contact": contact}
    result = pair_report(read, index, keys, contexts=contexts, records=records,
                         contact=contact, summary_only=True)
    summaries = result["historical_summaries"]
    regressions = [
        {"trial": trial, "model": model, "measurement": metric, **finding}
        for trial, models in summaries.items() for model, scores in models.items() if model != "original"
        for metric, score in scores.items()
        if (finding := score.get("worst_regression_vs_original"))
    ]
    status = ("historical_exploratory" if result["current_summary"] else
              "unavailable_measurement" if result["observation_counts"]["recorded_occurrences"] else
              "unsupported_format" if result["unsupported"] else "historical_lead_only")
    return {"status": status, "current_static_contact": contact,
            "relationships": result["relationships"], "counts": result["observation_counts"],
            "current_summary": result["current_summary"], "historical_summaries": summaries,
            "current_vs_archived_original": result["current_vs_archived_original"],
            "archived_regressions": regressions, "unsupported": result["unsupported"],
            "missing": result["missing"], "archive_comparison_counts": result["archive_comparison_counts"]}


def geographic(read, index, key, context, sheet, baseline, records):
    if "error" in context:
        return {"status": "execution_failure", "error": context["error"]}
    absolute, _, path, issue, unsupported = evaluate_absolute(
        read, index, context, sheet, baseline, records,
    )
    summary = absolute["summary"]
    current = summary["current"]
    unresolved = any(row["unresolved"] for row in records if row["category"] == "geographic_control")
    status = ("historical_exploratory" if any(current.values()) else
              "unresolved_identity" if unresolved else "unsupported_format" if unsupported else "missing_evidence")
    return {"status": status, "report": path, "summary": summary, "support": absolute["support"],
            "unsupported": unsupported, "adapter_note": issue}


def historical_grid(read, study, key):
    if not REFERENCE.expanduser().is_file():
        return {"status": "missing_evidence", "reference": str(REFERENCE)}
    number = int(key.split(":")[1][-4:])
    result = replay_geographic(read, REFERENCE, number, study=study())
    scenarios = [
        {"source_convention": scenario["source_convention"], "target_convention": scenario["target_convention"],
         "models": {name: {role: {field: metrics[field] for field in ("count", "before", "after")}
                           for role, metrics in model["roles"].items()}
                    for name, model in scenario["models"].items()}}
        for scenario in result["scenarios"]
    ]
    return {"status": "historical_exploratory", "reference": result["reference"],
            "scenarios": scenarios, "limitations": result["limitations"]}


def clipping(read, inputs, entry):
    result = diagnose(read, inputs, entry)
    return {"status": "supported_static_measurement", **result}


def priority(row, pairs):
    """Issue queues can overlap. Protected and human-review entries stay out of trial leads."""
    flags = []
    if row["protected"]:
        flags.append("Protected placements")
    if row["pending_review"]:
        flags.append("Human review requirements")

    clip = row["clipping"]
    excluded = (clip.get("historical_controls") or {}).get("excluded_picks")
    static = clip.get("placement_static", {}).get("potential_boundaries", {})
    if (excluded or clip.get("display_exception") or clip.get("complementary_trial")
            or row["feature_clipping"]["status"] == "historical_exploratory"):
        flags.append("Historical structure preservation concerns")
    elif static.get("crop_cuts_source") or static.get("mask_cuts_crop_area"):
        flags.append("Static clipping leads")
    if any(pair.get("archived_regressions") for pair in pairs):
        flags.append("Neighbor conflicts for joint investigation")

    if not row["protected"] and not row["pending_review"]:
        geo = row["geography"]
        if geo.get("summary", {}).get("current", {}).get("evaluation"):
            flags.append("Retained-original or correction investigations")
        if (geo["status"] == "historical_exploratory" or row["historical_grid"]["status"] == "historical_exploratory"
                or row["evidence"]["exact"].get("geographic_control")
                or any(pair["status"] == "historical_exploratory" for pair in pairs)):
            flags.append("New historical controls required")
        else:
            flags.append("Insufficient evidence for further automated conclusions")
    return flags


def queue_text(rows, counts):
    groups = defaultdict(list)
    for row in rows:
        for flag in row["research_queue"]:
            groups[flag].append(row)
    lines = ["# 1901 research queue", "",
             f"{len(rows)} exact placements. Tracker statuses {counts}.", "",
             "Queues overlap. Saved discrepancies come from exposed historical picks. Static contact, "
             "index adjacency and evidence counts only identify leads. All entries need independent "
             "evidence to establish geographic accuracy or complete structure coverage.", "",
             "Historical map shares use ordinary static footprints. 1891 uses positive union area. "
             "1957 candidates require 1% from an individual region. See collection.json for exact "
             "regions, named displays, unscored or missing masks and the archived comparison. "
             "Report paths are relative to the lab root.", ""]
    order = (
        "Protected placements", "Human review requirements", "Retained-original or correction investigations",
        "Neighbor conflicts for joint investigation", "Historical structure preservation concerns",
        "Static clipping leads", "New historical controls required",
        "Insufficient evidence for further automated conclusions",
    )
    for title in order:
        members = groups[title]
        lines.extend((f"## {title} ({len(members)})", ""))
        for row in members:
            current = row["geography"].get("summary", {}).get("current", {}).get("evaluation")
            metric = (f", historical evaluation {current['rmse']['m']:.3f} m RMSE at "
                      f"{current['count']} picks" if current else "")
            references = row["historical_references"]
            refs = []
            for edition, coverage in references["ordinary"].get("editions", {}).items():
                if coverage["regions"]:
                    refs.append(f"{edition} {coverage['union_pct']:.1f}% union, "
                                f"{sum(h['candidate'] for h in coverage['regions'])} candidates")
            context = "; ".join(refs) or "no measured historical map overlap"
            if any(h["flags"] for d in references["ordinary"].get("editions", {}).values() for h in d["regions"]):
                context += "; see region quality flags"
            lines.append(f"- `{row['key']}` ({row['tracker_status']}{metric}) — {context}")
            if row["investigation_links"]:
                lines.append("  Reports " + ", ".join(f"`{p}`" for p in row["investigation_links"]))
        lines.append("")
    lines.extend(("## Previous research", "",
                  "See docs/runs/20261220T0647Z-offline-7/README.md for the original Phase 7 priorities. "
                  "The linked reports record the subsequent Phase 8A and 8B placement decisions.", ""))
    return "\n".join(lines)


def batch(root, run, history_path, directory, keys, resume):
    started = time.monotonic()
    network.set_network_enabled(False)
    requested = directory.expanduser()
    directory = requested.resolve()
    # Validate the directory itself on creation and a child path on resume.
    if requested.is_symlink():
        raise ValueError("Choose a real batch directory")
    output_path(root, directory / ".output-path-check" if resume else directory)
    resources = json.loads(run(sys.executable, "-B", "scripts/lab-cache.py", "check"))
    parent = next(p for p in (directory, *directory.parents) if p.exists())
    if not resources["ready"] or shutil.disk_usage(parent).free < resources["reserve_bytes"] + 8 * 1024**2:
        raise ValueError("Batch output or cache volume is below the disk reserve")

    read = cache(lambda path: read_checkpoint(root / path))
    tracker = read("data/placement-tracker.json")
    entries = {entry["key"]: entry for entry in tracker["entries"]}
    if len(entries) != len(tracker["entries"]):
        raise ValueError("Duplicate tracker keys")
    if resume and not keys:
        keys = read_checkpoint(directory / "manifest.json")["keys"]
    selection = selection_for(entries, keys)
    selected = set(selection)
    tracked = run("git", "ls-files", "-z").split("\0")
    paths = {p for p in tracked if p and (p.startswith("scripts/") or
             Path(p).suffix.lower() in {".json", ".jsonl", ".geojson", ".csv", ".tsv", ".md"})}
    paths.update(("review.html", "scripts/lab_batch.py"))
    inputs = load_inputs(read, history_path)
    sheets, _, inventory = inputs
    manifest = {"schema": SCHEMA, "keys": selection, "inputs": fingerprint(root, run, inventory, paths)}
    run("node", "scripts/check-1901.cjs")
    index = build_index(root, tracked[:-1], read_json=read)
    references = References(root)
    locks = {row["key"]: row for row in read("data/approved-anchors.json")["approvals"]}
    baseline = read("data/baseline-1901.json")["source"]["commit"]

    by_key = defaultdict(list)
    for row in index.records.values():
        locations = set(row["keys"])
        locations.update(k for ref in row["unresolved"] for k in ref["candidates"])
        for key in locations:
            by_key[key].append(row)
    specs = defaultdict(list)
    for spec in examples():
        specs[spec["key"]].append(spec)

    @cache
    def old_sheets():
        blob = run("git", "cat-file", "blob", REPLAY_VIEWER)
        return {s["id"] + ":" + s.get("part", ""): s
                for s in json.loads(re.search(r"const SHEETS=(.*?);", blob)[1])}

    @cache
    def study():
        return load_study(REFERENCE)

    def features(key):
        if key not in specs:
            return {"status": "missing_evidence"}
        if not (root / RECORD).is_file():
            return {"status": "missing_evidence", "report": RECORD}
        states = recorded(key, read(RECORD), sheets[key], old_sheets().get(key))
        return {"status": "historical_exploratory" if states else "unsupported_format",
                "features": [measure(spec, sheets[key], states) for spec in specs[key]]}

    def complementary(name):
        keys_for_case = (KEY49, KEY67) if name == "49-67" else (KEY47,)
        live = {key: Plane(key, sheets[key].get("r", "full"), entries[key]["currentAnchors"],
                           sheets[key].get("k")) for key in keys_for_case}
        report = (replay49 if name == "49-67" else replay47)(live)
        return {"status": "historical_exploratory", "case": report["case"],
                "evidence": report["evidence"], "features": report["features"],
                "variants": {name: item["coverage"] for name, item in report["variants"].items()}}

    contexts = {}

    def placement_row(key):
        entry = entries[key]
        clip = diagnostic(lambda: clipping(read, inputs, entry))
        context = contexts[key]
        grid = (diagnostic(lambda: historical_grid(read, study, key))
                if key in {"g02629190101:02629_01_1901-0027:", "g02629190101:02629_01_1901-0028:"}
                else {"status": "missing_evidence"})
        return {"key": key, "tracker_status": entry["status"], "tracker_report": entry.get("report"),
                "protected": key in locks,
                "pending_review": key in index.pending_originals or entry["status"] == "candidate_pending_review",
                "clipping": clip, "historical_references": references.placement(key),
                "geography": diagnostic(lambda: geographic(
                    read, index, key, context, sheets[key], baseline, by_key[key],
                )),
                "historical_grid": grid, "feature_clipping": diagnostic(lambda: features(key))}

    with checkpoint(directory, manifest, resume):
        rows, pairs, reused = [], [], 0
        for key, entry in entries.items():
            try:
                contexts[key] = placement_context(read, index, sheets, locks, key)
            except ERRORS as exc:
                contexts[key] = {"error": f"{type(exc).__name__}: {exc}"}
        polygons = {}
        for key, context in contexts.items():
            if "error" not in context:
                try:
                    polygons[key] = grid_footprint(context)
                except ERRORS as exc:
                    context["contact_error"] = f"{type(exc).__name__}: {exc}"
        for key in selection:
            row, cached = unit(directory, "placement-" + key, lambda: placement_row(key))
            reference_records = index.add_map_references(row["historical_references"])
            row = {**row, "evidence": evidence_for(by_key[key] + reference_records, key),
                   "investigation_links": sorted({
                       p["path"] for r in by_key[key] if r["category"] == "research_lead"
                       for p in r["provenance"]
                   } | ({row["tracker_report"]} if row["tracker_report"] else set()))}
            rows.append(row)
            reused += cached
        by_pair = pair_inputs(index.records.values(), polygons, selected)
        neighbors = defaultdict(list)
        for (left, right), records in sorted(by_pair.items()):
            keys_pair = (left, right)
            pair, cached = unit(directory, "pair-" + "-".join(keys_pair), lambda: diagnostic(
                lambda: seam_diagnostic(read, index, keys_pair, contexts, polygons, records),
            ))
            pair = {"keys": list(keys_pair), **pair}
            pairs.append(pair)
            reused += cached
            neighbors[left].append(pair)
            neighbors[right].append(pair)
        complementary_cases = {}
        for name, members in (("49-67", (KEY49, KEY67)),
                              ("47-65", (KEY47, KEY65 + "a", KEY65 + "c"))):
            if selected.intersection(members):
                result, cached = unit(directory, "complement-" + name,
                                      lambda: diagnostic(lambda: complementary(name)))
                complementary_cases[name] = result
                reused += cached
        categories = ("evidence", "geography", "historical_grid", "clipping", "feature_clipping",
                      "historical_references")
        for row in rows:
            links = neighbors[row["key"]]
            row["neighbor_coverage"] = dict(Counter(pair["status"] for pair in links))
            row["research_queue"] = priority(row, links)
        points, ties = Counter(), Counter()
        for row in rows:
            if row["clipping"]["status"] == "supported_static_measurement":
                _, controls = control_entry(read, inputs[1], row["key"])
                if controls is not None:
                    count_controls(controls, row["key"], points, ties)
        status = dict(Counter(row["tracker_status"] for row in rows))
        coverage = {name: dict(Counter(row[name]["status"] for row in rows)) for name in categories}
        coverage["seams"] = dict(Counter(pair["status"] for pair in pairs))
        coverage["complementary_clipping"] = dict(Counter(case["status"] for case in complementary_cases.values()))
        evidence_errors = {p: item["error"] for p, item in index.files.items() if "error" in item}
        contact_errors = {key: context.get("error") or context["contact_error"]
                          for key, context in contexts.items() if "error" in context or "contact_error" in context}
        failures = sum(counts.get("execution_failure", 0) for counts in coverage.values())
        summary = {"processed": len(rows), "unique_keys": len({row["key"] for row in rows}),
                   "tracker_status": status, "coverage": coverage,
                   "protected": sum(row["protected"] for row in rows),
                   "pending_review": sum(row["pending_review"] for row in rows),
                   "placements_without_neighbor_leads": sum(not row["neighbor_coverage"] for row in rows),
                   "research_queue": dict(Counter(flag for row in rows for flag in row["research_queue"])),
                   "exact_point_uses_beyond_first": sum(points.values()) - len(points),
                   "exact_seam_records_beyond_first": sum(ties.values()) - len(ties),
                   "execution_failures": failures, "evidence_file_errors": len(evidence_errors),
                   "contact_geometry_errors": len(contact_errors),
                   "rendered_visibility_unknown": len(rows), "collection_building_coverage_unknown": len(rows)}
        paths_now = run("git", "ls-files", "-z").split("\0")
        if paths_now != tracked or manifest["inputs"] != fingerprint(
            root, run, load_inputs(lambda p: read_checkpoint(root / p), history_path)[2], paths,
        ):
            raise ValueError("Inputs changed during the batch. Completed diagnostics were preserved.")
        reference_summary = references.collection_summary([row["historical_references"] for row in rows])
        summary["historical_reference_coverage"] = reference_summary["current_candidate_combinations"]
        report = {"schema": SCHEMA, "inputs": manifest["inputs"], "summary": summary,
                  "scope": "collection" if len(rows) == 260 else "exact-key subset",
                  "evidence_inventory": index.summary(), "evidence_errors": evidence_errors,
                  "contact_errors": contact_errors, "placements": rows, "neighbor_pairs": pairs,
                  "complementary_clipping": complementary_cases,
                  "historical_reference_catalog": {"summary": reference_summary, **references.metadata()}}
        report_path = directory / "collection.json"
        queue_path = directory / "research-queue.md"
        # Derived files are deterministic. Verify existing artifacts on resume.
        if not report_path.exists():
            save_report(report_path, report)
        elif encoded(read_checkpoint(report_path)) != encoded(report):
            raise ValueError("Existing collection report differs from checkpoint results")
        queue = queue_text(rows, status)
        if not queue_path.exists():
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory) as stream:
                stream.write(queue)
                stream.flush()
                os.fsync(stream.fileno())
                os.link(stream.name, queue_path)
        elif queue_path.read_text(encoding="utf-8") != queue:
            raise ValueError("Existing research queue differs from checkpoint results")
    return {"ok": not (failures or evidence_errors or contact_errors), "directory": str(directory),
            "summary": summary, "reused_units": reused, "elapsed_seconds": round(time.monotonic() - started, 3),
            "report_bytes": report_path.stat().st_size, "queue_bytes": queue_path.stat().st_size}
