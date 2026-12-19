"""Sequential offline collection screening using the single-placement diagnostic."""

from collections import Counter
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import tempfile

from shapely.errors import GEOSException

from lab_clipping import control_entry, diagnose, load_inputs


def digest(data):
    return hashlib.sha256(data).hexdigest()


def output_path(root, output):
    path = output.expanduser().resolve()
    protected = [
        root, Path.home() / "oih-data", Path.home() / "oih-cache",
        Path(os.environ.get("OIH_ARCHIVE_DIR", "~/oih-data/archives")).expanduser(),
        Path(os.environ.get("OIH_CACHE_DIR", "~/oih-cache")).expanduser(),
    ]
    if any(path.is_relative_to(p.resolve()) for p in protected) or any(
        (parent / ".git").exists() for parent in path.parents
    ):
        raise ValueError("Choose a report path outside Git, lab data and cache")
    if path.exists() or output.expanduser().is_symlink():
        raise FileExistsError(f"Report already exists: {path}")
    return path


def save_report(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent) as stream:
        json.dump(report, stream, separators=(",", ":"), allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
        # Publish the complete file atomically without replacing a concurrent result.
        os.link(stream.name, path)


def count_controls(control, key, points, seams):
    """Count exact recorded point reuse and direction-independent seam records."""
    point_uses = []
    seam_uses = []
    for row in control.get("observations", []):
        point_uses.append((key, tuple(row["uv"])))
    for tie in control.get("seams", []):
        own = (key, tuple(tie["uv"]))
        peer = (tie["neighbor"], tuple(tie["neighborUV"]))
        point_uses.extend((own, peer))
        seam_uses.append(tuple(sorted((own, peer))))
    points.update(point_uses)
    seams.update(seam_uses)


def screen(root, run, history_path, output, keys):
    destination = output_path(root, output)
    hashes = {}

    @lru_cache(maxsize=None)
    def content(path):
        data = (root / path).read_bytes()
        hashes[path] = digest(data)
        return data

    @lru_cache(maxsize=None)
    def read(path):
        return json.loads(content(path))

    tracker = read("data/placement-tracker.json")
    entries = {entry["key"]: entry for entry in tracker["entries"]}
    if len(entries) != len(tracker["entries"]):
        raise ValueError("Duplicate placement keys in tracker")
    if keys and (len(set(keys)) != len(keys) or set(keys) - entries.keys()):
        raise ValueError("Subset keys must be distinct exact tracker keys including the part")
    selection = [entry for key, entry in entries.items() if not keys or key in keys]

    revision = run("git", "rev-parse", "HEAD").strip()
    for path in (
        "review.html", "data/approved-anchors.json", "scripts/check-1901.cjs",
        "scripts/pipeline.py", "scripts/lab_screen.py", "scripts/lab_clipping.py",
        "scripts/lab_coordinates.py", "scripts/lab_inventory.py",
    ):
        content(path)
    run("node", "scripts/check-1901.cjs")
    inputs = load_inputs(read, history_path)
    _, history, inventory = inputs
    points, seams = Counter(), Counter()
    missing, findings = Counter(), Counter()
    rows = []
    for entry in selection:
        key = entry["key"]
        try:
            row = diagnose(read, inputs, entry)
            path = entry.get("report")
            if path:
                content(path)
            row["tracker_report"] = path
            row["pending_review"] = (key in tracker["unchangedReview"]
                                     or entry["status"] == "candidate_pending_review")
            control_path, controls = control_entry(read, history, key)
            for saved in (row["display_exception"], row["complementary_trial"], row["pbx"]):
                if saved and saved.get("saved_render_evidence"):
                    content(saved["saved_render_evidence"])
            if controls is not None:
                row["first_run_status"] = controls["status"]
                count_controls(controls, key, points, seams)
            else:
                row["first_run_status"] = None
            historical = row["historical_controls"]
            row["evidence_gaps"] = [
                name for name, absent in (
                    ("original_dimensions", row["original_scan"]["pixels"] is None),
                    ("historical_response_dimensions", row["historical_response"]["pixels"] is None),
                    ("first_run_report", control_path is None),
                    ("saved_control_picks", not historical or not historical["saved_pick_count"]),
                    ("neighbor_evidence", not (
                        (historical and historical["neighbor_tie_counts"])
                        or row["display_exception"] or row["complementary_trial"]
                    )),
                ) if absent
            ]
            missing.update(row["evidence_gaps"])
            excluded = historical["excluded_picks"] if historical else []
            findings.update({
                "static_crop_cuts": int(bool(row["placement_static"]["potential_boundaries"]["crop_cuts_source"])),
                "static_mask_reductions": int(row["placement_static"]["potential_boundaries"]["mask_cuts_crop_area"]),
                "display_exceptions": int(row["display_exception"] is not None),
                "placements_with_excluded_pick_records": int(bool(excluded)),
                "excluded_pick_records": len(excluded),
            })
        except (OSError, KeyError, TypeError, ValueError, GEOSException) as exc:
            row = {"key": key, "tracker_status": entry["status"],
                   "error": f"{type(exc).__name__}: {exc}",
                   "rendered_visibility": None, "building_coverage": None}
        rows.append(row)

    failures = sum("error" in row for row in rows)
    summary = {
        "requested": len(selection), "processed": len(rows) - failures, "failures": failures,
        "status_counts": dict(Counter(e["status"] for e in selection)),
        "missing_evidence": dict(missing), "findings": dict(findings),
        "exact_point_uses_beyond_first": sum(points.values()) - len(points),
        "exact_seam_records_beyond_first": sum(seams.values()) - len(seams),
        "unknown_rendered_visibility": len(rows), "unknown_building_coverage": len(rows),
    }
    report = {
        "schema": 1, "ok": failures == 0, "scope": "subset" if keys else "collection",
        "revision": revision, "input_sha256": hashes,
        "inventory_metadata_sha256": (digest(json.dumps(inventory, sort_keys=True).encode())
                                      if inventory else None),
        "interpretation": "Counts are evidence records. Distinct recorded points may share sources "
                          "or refer to the same feature. Static clipping does not establish "
                          "geographic error, rendered visibility or building coverage.",
        "summary": summary, "placements": rows,
    }
    # Catch concurrent edits to any files used for the report.
    if run("git", "rev-parse", "HEAD").strip() != revision or any(
        digest((root / path).read_bytes()) != sha for path, sha in hashes.items()
    ):
        raise ValueError("Inputs changed during screening. Start a fresh run.")
    save_report(destination, report)
    return {"ok": report["ok"], "report": str(destination), **summary}
