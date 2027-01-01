"""Read-only local commands for the 1901 Des Moines Sanborn lab."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CACHE = (sys.executable, "-B", "scripts/lab-cache.py")
HISTORY = "data/history/2026-12-17/acquisitions.json"


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def run(*command):
    return subprocess.run(
        command,
        cwd=ROOT,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def audit():
    checks = {}
    for name, command in (
        ("cache", (*CACHE, "check")),
        ("archives", (*CACHE, "audit")),
        ("viewer", ("node", "scripts/check-1901.cjs")),
    ):
        try:
            output = run(*command)
            details = output.strip() if name == "viewer" else json.loads(output)
            if name == "cache" and details.get("ready") is not True:
                raise ValueError("Cache readiness was not confirmed")
            checks[name] = {"ok": True, "details": details}
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or exc.stdout).strip().splitlines()
            checks[name] = {
                "ok": False,
                "exit_code": exc.returncode,
                "error": detail[:8] or ["Validator failed without a diagnostic"],
            }
        except (OSError, ValueError) as exc:
            checks[name] = {"ok": False, "error": [str(exc)]}
    return {"ok": all(check["ok"] for check in checks.values()), "checks": checks}


def status(tracker):
    entries = tracker["entries"]
    counts = Counter(entry["status"] for entry in entries)
    candidates = counts["candidate_pending_review"]
    unchanged = tracker["unchangedReview"]
    return {
        "placements": len(entries),
        "distinct_scans": len({entry["key"].rsplit(":", 1)[0] for entry in entries}),
        "status_counts": {name: counts[name] for name in (
            "approved", "candidate_pending_review", "retained_original",
            "deferred", "rejected", "unexamined",
        )},
        "pending_review": candidates + len(unchanged),
        "unchanged_pending_review": unchanged,
        "first_run_indexed_placements": len(read_json(HISTORY)["byKey"]),
        "resources": json.loads(run(*CACHE, "status")),
    }


def placement(tracker, source_id, part):
    key = f"{source_id}:{part}"
    matches = [entry for entry in tracker["entries"] if entry["key"] == key]
    if len(matches) != 1:
        raise ValueError(f"Expected one tracker entry for {key!r}, found {len(matches)}")
    return matches[0]


def inspect(tracker, source_id, part):
    entry = placement(tracker, source_id, part)
    key = entry["key"]
    approvals = read_json("data/approved-anchors.json")["approvals"]
    history = read_json(HISTORY)["byKey"]
    historical = None
    if key in history:
        historical, = json.loads(run(
            sys.executable, "-B", "scripts/first-run-summary.py", key,
        ))
    return {
        "current": entry,
        "repository_approval": next((a for a in approvals if a["key"] == key), None),
        "pending_review": key in tracker["unchangedReview"]
        or entry["status"] == "candidate_pending_review",
        "historical_first_run": historical,
    }


def print_clipping(result):
    def show_layer(name, layer):
        mask = layer["mask_uv"]
        polygon = f"{len(mask)} mask vertices" if mask is not None else "no polygon mask"
        print(f"{name} | {layer['region']} | {polygon} | "
              f"{layer['retained_crop_fraction']:.2%} of crop retained")
        print(f"  Nominal original pixel bounds {layer['nominal_source_bounds_px'] or 'unknown'}")
        for boundary, sides in layer["potential_boundaries"].items():
            if sides:
                description = "" if sides is True else f" ({', '.join(sides)})"
                print(f"  {boundary.replace('_', ' ')}{description}")

    print(f"{result['key']} | tracker status {result['tracker_status']}")
    print(f"Original scan pixels {result['original_scan']['pixels'] or 'unknown'}")
    print(f"Historical response pixels {result['historical_response']['pixels'] or 'unknown'}")
    show_layer("Placement static", result["placement_static"])
    exception = result["display_exception"]
    if exception:
        print(f"{exception['view']} exception | {exception['record']}")
        print(f"  {exception['operation']}")
        for name, layer in exception["layers"].items():
            show_layer(name, layer)
        print(f"  Linked with {', '.join(exception['linked_with'])}")
        print(f"  PBX {exception['pbx']} | saved evidence {exception['saved_render_evidence']}")
    trial = result["complementary_trial"]
    if trial:
        print(f"Unapplied complementary trial with {trial['partner']} | {trial['record']}")
        print(f"  {trial['scope']}")
    if result["same_scan_parts"]:
        print(f"Other parts of this scan {', '.join(result['same_scan_parts'])}")
    controls = result["historical_controls"]
    if controls:
        print(f"First-run control picks {controls['saved_pick_count']} | {controls['report']}")
        for key, count in controls["neighbor_tie_counts"].items():
            print(f"  Neighbor {key} | saved ties {count}")
        for pick in controls["excluded_picks"]:
            stages = [name for name, field in (
                ("crop", "outside_crop"), ("static footprint", "outside_static"),
                ("Revised exception", "outside_revised"),
            ) if pick[field]]
            if pick["neighbor"] and pick["neighbor"]["outside_static"]:
                stages.append(f"neighbor {pick['neighbor']['key']} static footprint")
            print(f"  {pick['feature']} outside {', '.join(stages)}")
    else:
        print("First-run controls unknown")
    if result["pbx"].get("saved_render_evidence"):
        print(f"Historical PBX comparisons {result['pbx']['saved_render_evidence']}")
    print("Ordinary first-load PBX trim, current rendered visibility and building coverage unknown")


def print_report(command, result):
    if command == "fast-check":
        from lab_fast_check import print_fast_check

        print_fast_check(result)
        return
    if command == "reference":
        from lab_reference import print_reference

        print_reference(result)
        if path := result.get("output"):
            print(f"Report {path}")
        return
    if command == "joint-fit":
        from lab_joint_fit import print_fit

        print_fit(result)
        return
    if command == "joint":
        from lab_joint import print_joint

        print_joint(result)
        return
    if command == "evaluate":
        from lab_candidate_replay import print_candidate

        print_candidate(result)
        return
    if command == "seam":
        from lab_seam_replay import print_pair

        print_pair(result)
        return
    if command == "geo":
        from lab_geographic_replay import print_geographic

        print_geographic(result)
        return
    if command == "align":
        from lab_model_comparison import print_comparison

        print_comparison(result)
        return
    if command == "translate":
        from lab_alignment_replay import print_translation

        print_translation(result)
        return
    if command == "evidence":
        if "current" in result:
            entry = result["current"]
            print(f"{entry['key']} | current tracker status {entry['status']}")
            counts = Counter((row["match"], row["category"]) for row in result["evidence"])
            for (match, category), count in sorted(counts.items()):
                print(f"{category.replace('_', ' ')} | {match.replace('_', ' ')} {count}")
            for path in result["files"]:
                print(f"  {path}")
        else:
            report = result["summary"]
            print(f"{report['placements']} tracker placements | revision {result['revision'][:12]}")
            for category, counts in report["coverage"].items():
                print(f"{category.replace('_', ' ')} | {counts['exact_placements']} placements, "
                      f"{counts['records']} records, {counts['new_records']} newly recognized")
            print(f"Unresolved reference occurrences {report['unresolved_reference_occurrences']}")
            print(f"Files by disposition {report['files_by_disposition']}")
            if network := report.get("historical_network"):
                print(f"Historical network | {network['reported_pair_count']} seam pairs, "
                      f"{network['pairs_also_indexed_as_relative_seams']} also indexed, "
                      f"{len(network['network_only_pairs'])} historical-only, "
                      f"{len(network['unresolved_reported_pairs'])} unresolved")
        for path, error in result["errors"].items():
            print(f"Error reading {path} | {error}")
        return
    if command == "batch":
        summary = result["summary"]
        print(f"{summary['unique_keys']} unique placements | {result['elapsed_seconds']:.3f} s | "
              f"{result['reused_units']} resumed work items")
        for name, counts in summary["coverage"].items():
            print(f"{name} | {counts}")
        print("Historical map candidates", summary["historical_reference_coverage"])
        print(f"Collection report {result['report_bytes']:,} bytes")
        print(f"Results {result['directory']}")
        return
    if command == "screen":
        print(f"{result['processed']}/{result['requested']} placements screened, "
              f"{result['failures']} failures")
        print("Tracker status | " + ", ".join(
            f"{status} {count}" for status, count in result["status_counts"].items()))
        for title, field in (("Missing evidence", "missing_evidence"), ("Findings", "findings")):
            values = ", ".join(f"{name.replace('_', ' ')} {count}"
                               for name, count in result[field].items() if count)
            print(f"{title} | {values or 'none recorded'}")
        print(f"Repeated exact records | point uses {result['exact_point_uses_beyond_first']}, "
              f"seam records {result['exact_seam_records_beyond_first']}")
        print("Rendered visibility and building coverage unknown for all selected placements")
        print(f"Report {result['report']}")
        return
    if command == "audit":
        for name, check in result["checks"].items():
            print(f"{name} {'passed' if check['ok'] else 'failed'}")
            if not check["ok"]:
                print("  " + "\n  ".join(check["error"]))
        return
    if command == "status":
        print(f"{result['placements']} placements across {result['distinct_scans']} scans")
        counts = result["status_counts"]
        print(", ".join(f"{count} {name.replace('_', ' ')}" for name, count in counts.items()))
        print(f"{result['pending_review']} pending review "
              f"(unchanged originals in review {len(result['unchanged_pending_review'])})")
        print(f"{result['first_run_indexed_placements']} placements indexed in first-run history")
        resources = result["resources"]
        gib = 1024 ** 3
        print(f"{resources['zip_count']} archive ZIPs, "
              f"{resources['cache_bytes'] / gib:.2f}/{resources['cache_cap_bytes'] / gib:.2f} GiB cache")
        print(f"Free space (GiB) | Mac {resources['mac_free_bytes'] / gib:.2f}, "
              f"cache volume {resources['cache_volume_free_bytes'] / gib:.2f}, "
              f"reserve {resources['reserve_bytes'] / gib:.2f}")
        return
    if command == "clip":
        print_clipping(result)
        return
    entry = result["current"]
    approval = "recorded" if result["repository_approval"] else "unrecorded"
    pending = "yes" if result["pending_review"] else "no"
    print(entry["key"])
    print(f"Current tracker status {entry['status']} | "
          f"repository approval {approval} | pending review {pending}")
    print(f"Current anchors {entry['currentAnchors']}")
    if entry.get("report"):
        print(f"Current report {entry['report']}")
    historical = result["historical_first_run"]
    if historical:
        print(f"First-run historical status {historical['historical_status']}")
        print(f"First-run report {historical['report']}")
        print(historical["decision"])
    else:
        print("No first-run entry indexed for this key")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("audit", "status", "inspect", "clip", "screen", "evidence", "translate", "align", "geo", "seam",
                 "evaluate", "joint", "joint-fit", "batch", "reference", "fast-check"):
        command = commands.add_parser(name)
        command.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
        if name in ("inspect", "clip"):
            command.add_argument("source_id", help="Exact source ID")
            command.add_argument("part", help="Exact part, or '' for an unsplit scan")
        if name == "fast-check":
            command.add_argument("sheets", nargs="+", type=int, help="Unsplit East Screen sheet numbers")
        if name == "batch":
            command.add_argument("--output", required=True, type=Path, help="Batch directory outside Git")
            command.add_argument("--key", action="append", help="Exact placement key for subset runs")
            command.add_argument("--resume", action="store_true", help="Resume using verified completed work")
        if name == "reference":
            selection = command.add_mutually_exclusive_group()
            selection.add_argument("--key", help="Exact source ID plus colon and part")
            selection.add_argument("--point", nargs=2, type=float, metavar=("LON", "LAT"))
            selection.add_argument("--area", nargs=4, type=float, metavar=("WEST", "SOUTH", "EAST", "NORTH"))
            command.add_argument("--edition", choices=("1891", "1957"), action="append",
                                 help="Limit to an edition (default both)")
            command.add_argument("--output", type=Path, help="New detailed JSON file outside Git")
        if name == "screen":
            command.add_argument("--output", required=True, type=Path, help="New JSON path outside the lab")
            command.add_argument("--key", action="append", help="Exact placement key for subset runs")
        if name == "evidence":
            command.add_argument("placement", nargs="*", metavar="ID PART",
                                 help="Optional exact source ID and part, or '' for an unsplit scan")
        if name in ("translate", "align"):
            inputs = command.add_mutually_exclusive_group(required=True)
            inputs.add_argument("--input", type=Path, metavar="PATH", help="Compatible point-pair JSON")
            sheet = 27 if name == "translate" else 28
            inputs.add_argument(f"--sheet{sheet}", action="store_true", help=f"Replay saved Sheet {sheet} controls")
        if name == "geo":
            inputs = command.add_mutually_exclusive_group(required=True)
            for sheet in (27, 28):
                inputs.add_argument(f"--sheet{sheet}", dest="sheet", action="store_const", const=sheet)
            command.add_argument("--reference", type=Path, help="Saved oih-sheet28-study.json path")
        if name == "seam":
            command.add_argument("left", help="Exact source ID plus colon and part")
            command.add_argument("right", help="Exact source ID plus colon and part")
            command.add_argument("--summary", action="store_true", help="Omit per-feature details")
        if name == "joint-fit":
            command.add_argument("--input", required=True, type=Path, help="Frozen translation manifest")
            command.add_argument("--sha256", required=True, help="Previously recorded SHA-256")
        if name == "joint":
            command.add_argument("keys", nargs="+", help="Exact placement keys in comparison order")
        if name == "evaluate":
            command.add_argument("key", help="Exact source ID plus colon and part")
    args = parser.parse_args()
    if args.command == "evidence" and len(args.placement) not in (0, 2):
        parser.error("evidence takes either no placement or both exact source ID and part")
    try:
        if args.command == "audit":
            result = audit()
        elif args.command == "fast-check":
            from lab_fast_check import fast_check

            result = fast_check(read_json, args.sheets)
        elif args.command == "joint-fit":
            from lab_joint_fit import run_manifest

            run("node", "scripts/check-1901.cjs")
            result = run_manifest(args.input, args.sha256, read_json)
        elif args.command == "joint":
            from lab_evidence import build_index
            from lab_joint import joint_report

            run("node", "scripts/check-1901.cjs")
            index = build_index(ROOT, run("git", "ls-files").splitlines())
            result = joint_report(read_json, index, args.keys)
        elif args.command == "evaluate":
            from lab_candidate_replay import candidate_report
            from lab_evidence import build_index

            run("node", "scripts/check-1901.cjs")
            index = build_index(ROOT, run("git", "ls-files").splitlines(), args.key)
            result = candidate_report(read_json, index, args.key)
        elif args.command == "seam":
            from lab_evidence import build_index
            from lab_seam_replay import pair_report

            run("node", "scripts/check-1901.cjs")
            index = build_index(ROOT, run("git", "ls-files").splitlines(), args.left)
            result = pair_report(read_json, index, (args.left, args.right), summary_only=args.summary)
        elif args.command == "geo":
            from lab_geographic_replay import REFERENCE, replay_geographic

            result = replay_geographic(read_json, args.reference or REFERENCE, args.sheet)
        elif args.command == "align":
            from lab_alignment_replay import SHEET28, replay_sheet28
            from lab_model_comparison import compare_alignment

            path = SHEET28 if args.sheet28 else args.input
            record = read_json(path)
            result = replay_sheet28(record) if args.sheet28 else compare_alignment(record)
            result["input"] = str(path)
        elif args.command == "translate":
            from lab_alignment import analyze_translation
            from lab_alignment_replay import SHEET27, replay_sheet27

            path = SHEET27 if args.sheet27 else args.input
            record = read_json(path)
            result = replay_sheet27(record) if args.sheet27 else analyze_translation(record)
            result["input"] = str(path)
        elif args.command == "reference":
            from lab_reference import EDITIONS, References
            from lab_screen import output_path, save_report

            editions = sorted(set(args.edition)) if args.edition else EDITIONS
            result = References(ROOT, editions).query(key=args.key, lon_lat=args.point, bounds=args.area)
            if args.output:
                destination = output_path(ROOT, args.output)
                save_report(destination, result)
                result["output"] = str(destination)
        elif args.command == "batch":
            os.environ["PROJ_NETWORK"] = "OFF"
            from lab_batch import batch

            result = batch(ROOT, run, HISTORY, args.output, args.key, args.resume)
        elif args.command == "screen":
            from lab_screen import screen

            result = screen(ROOT, run, HISTORY, args.output, args.key)
        elif args.command == "evidence":
            from lab_evidence import build_index
            from lab_reference import References

            key = ":".join(args.placement) if args.placement else None
            revision = run("git", "rev-parse", "HEAD").strip()
            index = build_index(ROOT, run("git", "ls-files").splitlines(), key)
            references = References(ROOT)
            rows = [references.placement(k) for k in ([key] if key is not None else sorted(index.current))]
            for row in rows:
                index.add_map_references(row)
            result = (index.placement(key) if key is not None
                      else {"summary": index.summary(), "files": index.files})
            if key is None:
                result["historical_references"] = references.collection_summary(rows)
                result["historical_reference_editions"] = references.metadata(())["editions"]
            else:
                result["historical_references"] = rows[0]
            errors = {path: info["error"] for path, info in index.files.items() if "error" in info}
            if run("git", "rev-parse", "HEAD").strip() != revision:
                raise ValueError("Git revision changed during evidence indexing")
            result.update(revision=revision, errors=errors, ok=not errors)
        else:
            tracker = read_json("data/placement-tracker.json")
            if args.command == "clip":
                from lab_clipping import diagnose, load_inputs

                entry = placement(tracker, args.source_id, args.part)
                run("node", "scripts/check-1901.cjs")
                result = diagnose(read_json, load_inputs(read_json, HISTORY), entry)
            elif args.command == "status":
                result = status(tracker)
            else:
                result = inspect(tracker, args.source_id, args.part)
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr)
        return 130
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr.strip().splitlines()[-1:] if isinstance(
            exc, subprocess.CalledProcessError,
        ) else []
        error = detail[0] if detail else str(exc)
        if args.json:
            print(json.dumps({"ok": False, "error": error}))
        else:
            print(error, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_report(args.command, result)
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
