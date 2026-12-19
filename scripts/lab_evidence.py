"""Index saved evidence records without fitting, opening imagery or running research code."""

from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re

VOL1 = "g02629190101"
LINKED = tuple(f"{VOL1}:02629_01_1901-{end}" for end in ("0047:", "0065:a", "0065:c"))
CONTROL = "data/controls/"
UNIVERSITY = "docs/runs/university-overlap/"
JOINT = "docs/runs/20261219T0244Z-university/"
FOREST = "experiments/forest-20261218/"
S73 = "experiments/s73-20261218/"
RENDERER = "experiments/renderer-20261218/"
VERIFY = "docs/runs/20261218T0326Z-verification/"
CATALOG = "data/history/2026-12-17/acquisitions.json"
COMPARISONS = {
    UNIVERSITY + "north.json": {"": [49]},
    UNIVERSITY + "trials.json": {"47": [47], "48": [48]},
    UNIVERSITY + "samples.json": {"47EN": [47], "48EN": [48]},
    JOINT + "joint-results.json": {"49": [49], "65": ["65a", "65c"]},
    JOINT + "scores.json": {k: [k] for k in ("67", "65c", "64n", "66")},
    JOINT + "models.json": {"67": [67], "65c": ["65c"]},
    FOREST + "evaluation.json": {"63": [63], "69": [69]},
    FOREST + "selection.json": {"63": [63], "69": [69]},
    S73 + "choice.json": {"": [73]},
    S73 + "challenge.json": {"": [73]},
}
NOTES = {
    UNIVERSITY + "README.md": (47, 48, 49, 66, 67),
    JOINT + "SEAMS.md": (47, 49, "64n", "65a", "65c", 66, 67),
    FOREST + "MAP.md": (63, 69),
    FOREST + "HOUSES.md": (63, 69),
    S73 + "README.md": (73,),
    "docs/runs/linked-originals/README.md": (47, "65a", "65c"),
}


class EvidenceIndex:
    def __init__(self, tracker, history, selected=None):
        self.current = {e["key"]: e for e in tracker["entries"]}
        self.pending_originals = set(tracker.get("unchangedReview", []))
        self.history = history
        self.references = defaultdict(list)
        for key, entry in self.current.items():
            source = key.rsplit(":", 1)[0]
            volume = source.split(":", 1)[0]
            label = str(entry["sheet"])
            part = entry["part"] or ""
            for reference in {(None, label), (volume, label), (volume, label + part),
                              (None, source), (None, key)}:
                self.references[reference].append(key)
        self.records = {}
        self.files = {}
        self.missing_reports = {}
        self.selected = selected
        if selected is not None and selected not in self.current:
            raise ValueError(f"Unknown exact placement key {selected!r}")

    def resolve(self, ref, volume=None, part=None):
        label = str(ref) + (part or "")
        candidates = sorted(self.references.get((None, label) if ":" in label else (volume, label), []))
        return {"reference": label, "volume": volume,
                "key": candidates[0] if len(candidates) == 1 else None,
                "candidates": candidates if len(candidates) > 1 else []}

    def add(self, path, location, category, refs, data, *, generation, role=None,
            status=None, phase3=False, frame=None):
        exact = sorted({r["key"] for r in refs if r["key"]})
        unresolved = [r for r in refs if not r["key"]]
        if self.selected is not None and self.selected not in exact and not any(
            self.selected in ref["candidates"] for ref in unresolved
        ):
            return
        identity = json.dumps([category, exact, unresolved, frame, data], sort_keys=True, separators=(",", ":"))
        if identity not in self.records:
            self.records[identity] = {
                "category": category, "keys": exact, "unresolved": unresolved,
                "frame": frame, "data": data, "provenance": [],
            }
        origin = {"path": path, "record": location, "generation": generation, "role": role,
                  "historical_status": status, "phase3_recognized": phase3,
                  "validation": "exploratory"}
        origins = self.records[identity]["provenance"]
        if origin not in origins:
            origins.append(origin)

    def summary(self):
        coverage = defaultdict(set)
        recognized = defaultdict(set)
        later = defaultdict(set)
        gaps = Counter()
        records = Counter()
        duplicates = 0
        new_records = Counter()
        unresolved = {}
        volumes = defaultdict(set)
        unlocated = Counter()
        for row in self.records.values():
            category = row["category"]
            records[category] += 1
            duplicates += len(row["provenance"]) - 1
            coverage[category].update(row["keys"])
            if category in ("index_neighbor_lead", "street_index_lead"):
                for key in row["keys"]:
                    volumes[category].add(key.split(":", 1)[0])
                for ref in row["unresolved"]:
                    volumes[category].update(k.split(":", 1)[0] for k in ref["candidates"])
            if any(p["phase3_recognized"] for p in row["provenance"]):
                recognized[category].update(row["keys"])
            else:
                new_records[category] += 1
                later[category].update(row["keys"])
            if not row["keys"] and not row["unresolved"]:
                unlocated[category] += 1
            for ref in row["unresolved"]:
                gaps["ambiguous" if ref["candidates"] else "unmatched"] += 1
                unresolved[json.dumps(ref, sort_keys=True)] = ref
        return {
            "placements": len(self.current),
            "coverage": {name: {"records": records[name], "exact_placements": len(keys),
                                "new_records": new_records[name],
                                "new_exact_placements": len(later[name] - recognized[name])}
                         for name, keys in sorted(coverage.items())},
            "placements_without_exact_evidence_by_category": {
                name: len(self.current) - len(keys) for name, keys in sorted(coverage.items())
            },
            "unresolved_reference_occurrences": dict(gaps),
            "unresolved_references": list(unresolved.values()),
            "records_without_placement_references": dict(unlocated),
            "duplicate_record_provenances": duplicates,
            "files_by_disposition": dict(Counter(f["disposition"] for f in self.files.values())),
            "index_lead_volumes": {name: sorted(values) for name, values in volumes.items()},
            "missing_registry_reports": self.missing_reports,
        }

    def placement(self, key):
        rows = []
        paths = set()
        for row in self.records.values():
            if key in row["keys"] or any(key in ref["candidates"] for ref in row["unresolved"]):
                rows.append({"match": "exact" if key in row["keys"] else "candidate_only", **row})
                paths.update(p["path"] for p in row["provenance"])
        return {"current": self.current[key], "evidence": rows,
                "pending_review": key in self.pending_originals
                or self.current[key]["status"] == "candidate_pending_review",
                "files": {path: self.files[path] for path in sorted(paths)}}


def adapter(index, path, doc):
    """Read supported records in their own coordinate frames."""
    name = Path(path).name
    generation = "first_run" if path.startswith((CONTROL, "data/history/")) else str(Path(path).parent)

    def add(location, category, refs, data, **kwargs):
        index.add(path, location, category, refs, data, generation=generation, **kwargs)

    def sheet(ref, part=None):
        return index.resolve(ref, VOL1, part)

    def parcels(location, key, row, **meta):
        for field in ("parcelOID", "parcel_oid", "parcel"):
            if row.get(field) is not None:
                add(location, "parcel_reference", [key], {field: row[field]}, **meta)

    def pick(location, category, refs, row, *, status=None, phase3=False, frame=None, role=None):
        payload = {k: v for k, v in row.items() if k not in ("role", "status")}
        add(location, category, refs, payload, role=role or row.get("role"),
            status=row.get("status", status), phase3=phase3, frame=frame)
        if category == "geographic_control":
            parcels(location, refs[0], payload, status=row.get("status", status),
                    role=role or row.get("role"))

    def first_entry(row, location):
        actual = row["key"]
        key = index.resolve(actual)
        active_report = index.history.get(actual, {}).get("report") == path
        meta = {"status": row.get("status"), "phase3": active_report}
        for field, category in (("observations", "geographic_control"), ("seams", "relative_seam")):
            for i, value in enumerate(row.get(field, [])):
                refs = [key, index.resolve(value["neighbor"])] if field == "seams" else [key]
                frame = "unrotated crop UV " + str(row.get("sourceSHA256") or row.get("sha256") or actual)
                pick(f"{location}/{field}/{i}", category, refs, value, frame=frame, **meta)
        for field, category in (("decision", "research_lead"), ("directionalScreen", "geographic_comparison"),
                                ("models", "geographic_comparison"), ("discardedScreen", "geographic_comparison")):
            if field in row:
                add(f"{location}/{field}", category, [key], {field: row[field]}, status=row.get("status"))
        add(location, "historical_report", [key], {}, **meta)

    if path == CATALOG:
        for key, row in doc["byKey"].items():
            add(f"/byKey/{key}", "historical_investigation", [index.resolve(key)], row, phase3=True)
    elif path.endswith("/register.json") and path.startswith("data/history/"):
        for key, row in doc.items():
            add(f"/{key}", "historical_report", [index.resolve(key)], row, status=row["statusAtCloseout"])
    elif path.startswith(CONTROL) and isinstance(doc, dict) and "entries" in doc:
        for i, row in enumerate(doc["entries"]):
            first_entry(row, f"/entries/{i}")
    elif path == CONTROL + "65-47-display.json":
        add("/masks", "display_relationship", [index.resolve(k) for k in LINKED],
            {"operation": doc["operation"], "scope": "Revised 1901 only"}, phase3=True)
    elif path.startswith(CONTROL) and isinstance(doc, dict) and "key" in doc:
        generation = "later_saved_control" if "-202612" in name or name == "sheet47-original.json" else "first_run"
        first_entry(doc, "")
        for field in ("evidence", "measurements", "display", "sourceFile", "verification", "compositionReport"):
            if field in doc:
                add(f"/{field}", "research_lead", [index.resolve(doc["key"])],
                    {field: doc[field]}, status=doc.get("status"))
        if "composition" in doc:
            add("/composition", "display_relationship", [index.resolve(k) for k in LINKED[1:]],
                {"scope": "linked full-source main and inset"}, phase3=True)
    elif path == CONTROL + "sheet28-relative-ties.json":
        for i, row in enumerate(doc["observations"]):
            refs = [sheet(row[end]["sheet"], row[end]["part"]) for end in ("a", "b")]
            pick(f"/observations/{i}", "relative_seam", refs, row, frame="recorded endpoint crop UV")
    elif path.startswith(CONTROL) and isinstance(doc, dict) and (
        "sheet" in doc or name in ("sheet11-26-absolute-diagnostic.json",
                                   "sherman-hill-line-test-01.json", "downtown-27-28-line-test-01.json")
    ):
        for field, headings, category in (
            ("observations", "columns", "geographic_control"),
            ("points", "pointColumns", "geographic_control"),
            ("ties", "tieColumns", "relative_seam"), ("checks", "checkColumns", "geographic_control"),
            ("seams", "seamColumns", "relative_seam"), ("relative_checks", "", "relative_seam"),
            ("results", "", "geographic_comparison"),
        ):
            for i, raw in enumerate(doc.get(field, []) if isinstance(doc.get(field), list) else []):
                cols = doc.get(headings, doc.get("columns", []))
                row = raw if isinstance(raw, dict) else {"columns": cols, "values": raw}
                target = row.get("sheet", doc.get("sheet"))
                refs = [sheet(n) for n in row.get("sheets", [])]
                if target is not None:
                    refs.append(sheet(target))
                # These two comparison-only fields do not name both endpoints.
                pick(f"/{field}/{i}", category, refs,
                     row, status=doc.get("status"), frame=f"native frame in {path}",
                     role=row.get("group") or (raw[cols.index("partition")] if cols and
                          "partition" in cols and isinstance(raw, list) and len(raw) > cols.index("partition") else None))
    elif path == UNIVERSITY + "neighbors.csv":
        for line, row in enumerate(doc, 2):
            match = re.fullmatch(r"02629_0([12])_1901-0000", row["index"])
            volume = f"g0262919010{match[1]}" if match else None
            add(f"line {line}", "index_neighbor_lead",
                [index.resolve(row[k], volume) for k in ("base", "other")], row, role="adjacency lead")
    elif path == "sanborn1901_text.json":
        for i, (street, labels) in enumerate(doc["S"]):
            for j, label in enumerate(labels):
                add(f"/S/{i}/1/{j}", "street_index_lead", [index.resolve(label)],
                    {"street": street, "sheet": label}, role="street reference only")
        for i, row in enumerate(doc["N"]):
            add(f"/N/{i}", "research_lead", [index.resolve(row[3])],
                {"address_marker": row}, role="search marker, not a control")
    elif path in (JOINT + "plan.json", UNIVERSITY + "plan.json"):
        for label, groups in doc.items():
            if not label[0].isdigit() or not isinstance(groups, dict):
                continue
            for role in ("fit", "check", "checks"):
                for i, raw in enumerate(groups.get(role, [])):
                    fields = doc.get("columns", ["x", "y", "parcel", "vertex"])
                    row = dict(zip(fields, raw)) if len(fields) == len(raw) else {"values": raw}
                    pick(f"/{label}/{role}/{i}", "geographic_control", [sheet(label)], row,
                         role=role, frame=f"working image pixels as recorded in {path}")
    elif path == JOINT + "joint.json":
        for feature, raw in doc["pairs67to49"].items():
            add(f"/pairs67to49/{feature}", "relative_seam", [sheet(67), sheet(49)],
                {"feature": feature, "values": raw}, frame="joint working pixels")
        for group, refs in (("north", [sheet(49)]), ("other", [sheet(49)]),
                            ("fit", [sheet(65)]), ("check", [sheet(65)]), ("47pairs", [sheet(65), sheet(47)])):
            for i, row in enumerate(doc[group]):
                values = ({"values": row} if group == "47pairs" else
                          dict(zip(("x", "y", "parcel", "vertex"), row)))
                pick(f"/{group}/{i}", "relative_seam" if group == "47pairs" else "geographic_control",
                     refs, values, role=group, frame="joint working pixels")
    elif path in (S73 + "open.json", S73 + "reserved.json"):
        records = doc.get("observations", doc)
        for label, row in records.items():
            role = ("formerly reserved" if name == "reserved.json" else
                    "fit" if re.fullmatch(r"73-[0-7]", label) else "open exploratory")
            pick(f"/{'observations/' if name == 'open.json' else ''}{label}", "geographic_control",
                 [sheet(row["n"])], row, role=role, frame="s73 freeze.json frame")
    elif path in (FOREST + "training.json", FOREST + "checks.json"):
        for label, rows in doc.items():
            for i, row in enumerate(rows):
                pick(f"/{label}/{i}", "geographic_control", [sheet(label)], row,
                     role="fit/selection" if name == "training.json" else "formerly reserved/check",
                     frame="Forest design.json frame")
    elif path == FOREST + "continuity.json":
        for feature, row in doc["pairs"].items():
            left, _, right, _ = row["picks"]
            add(f"/pairs/{feature}", "relative_seam", [sheet(left), sheet(right)], {"feature": feature, **row})
        for feature, row in doc["houses"].items():
            add(f"/houses/{feature}", "parcel_reference", [sheet(row["sheet"])], {"feature": feature, **row},
                role="assessor-derived, exploratory")
    elif path == S73 + "score.json":
        for i, row in enumerate(doc["seams"]):
            pick(f"/seams/{i}", "relative_seam", [sheet(73), index.resolve(row["neighbor"], VOL1)], row)
        add("/scores", "geographic_comparison", [sheet(73)], {"models": sorted(doc["scores"])})
    elif path.startswith(UNIVERSITY) and isinstance(doc, dict) and {"clip49", "clip67"} <= doc.keys():
        add("", "clipping_observation", [sheet(49), sheet(67)],
            {k: v for k, v in doc.items() if k not in ("clip49", "clip67", "ownershipUV", "route67")},
            role="unapplied complementary trial", phase3=name == "refined-seam.json")
    elif path in COMPARISONS:
        for field, labels in COMPARISONS[path].items():
            row = doc[field] if field else doc
            add(f"/{field}" if field else "", "geographic_comparison", [sheet(n) for n in labels],
                {"saved_fields": sorted(row)}, role="historical model comparison")
    elif path == VERIFY + "points.csv":
        for line, row in enumerate(doc, 2):
            add(f"line {line}", "clipping_observation", [sheet(row["sheet"])], row, role="saved Safari probe")
    elif path == RENDERER + "results.json":
        for label, rectangles in doc["rectangles"].items():
            add(f"/rectangles/{label}", "clipping_observation", [sheet(label)], rectangles,
                role="saved scratch rendition")
    elif path == "docs/runs/linked-originals/west.json":
        add("", "clipping_observation", [index.resolve(k) for k in LINKED],
            {"sequences": len(doc), "scope": "saved Safari samples"}, phase3=True)
    elif path in (JOINT + "sources.json", S73 + "sources.json", UNIVERSITY + "south.json"):
        for label, row in doc.items():
            if re.fullmatch(r"\d+[a-z]?", label) and isinstance(row, dict):
                add(f"/{label}", "source_reference", [sheet(label)], row)
        for field in ("ids", "parcels"):
            if field in doc:
                add(f"/{field}", "parcel_reference", [sheet(n) for n in doc if n.isdigit()], doc[field],
                    role="shared source batch, no independence implied")
    elif path in (S73 + "freeze.json", FOREST + "design.json"):
        add("", "validation_protocol", [index.resolve(key) for key in doc["keys"]],
            {k: doc[k] for k in ("id", "identity", "lineage", "roles", "rule") if k in doc},
            role="historically frozen, now exposed")
    elif path in NOTES:
        add("", "research_lead", [sheet(n) for n in NOTES[path]],
            {"scope": "study narrative; linked for manual follow-up"}, role="unstructured")
    else:
        return False
    return True


def build_index(root, paths, selected=None):
    tracker_path = "data/placement-tracker.json"
    registries = {path: (root / path).read_bytes() for path in (tracker_path, CATALOG)}
    tracker = json.loads(registries[tracker_path])
    history = json.loads(registries[CATALOG])["byKey"]
    index = EvidenceIndex(tracker, history, selected)
    metadata = {
        tracker_path, "data/approved-anchors.json", "data/baseline-1901.json",
        "data/history/2026-12-17/tracker-interim.json", "data/history/2026-12-17/tracker-closeout.json",
        "data/history/2026-12-17/sha256.json", "data/history/2026-12-17/research-code.json",
    }
    for path in sorted(set(paths) | metadata | {CATALOG}):
        source = root / path
        suffix = source.suffix.lower()
        if suffix not in (".json", ".csv", ".geojson", ".jsonl", ".tsv") and path not in NOTES:
            continue
        record = {"disposition": "unsupported"}
        try:
            raw = registries[path] if path in registries else source.read_bytes()
            record["sha256"] = hashlib.sha256(raw).hexdigest()
            if path in metadata:
                record["disposition"] = ("archived_code_unread" if path.endswith("research-code.json")
                                         else "registry_or_manifest")
            elif suffix == ".md":
                adapter(index, path, None)
                record["disposition"] = "indexed"
            else:
                if suffix == ".csv":
                    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
                    doc = list(reader)
                    record["schema"] = reader.fieldnames
                elif suffix in (".json", ".geojson"):
                    doc = json.loads(raw)
                    record["schema"] = list(doc)[:8] if isinstance(doc, dict) else type(doc).__name__
                else:
                    doc = None
                if doc is not None and adapter(index, path, doc):
                    record["disposition"] = "indexed"
        except (OSError, TypeError, ValueError, KeyError, IndexError, AttributeError) as exc:
            record.update(disposition="error", error=f"{type(exc).__name__}: {exc}")
        index.files[path] = record
    for registry in (index.current, history):
        for key, entry in registry.items():
            report = entry.get("report")
            if report and report not in index.files:
                index.missing_reports.setdefault(report, set()).add(key)
    index.missing_reports = {path: sorted(keys) for path, keys in sorted(index.missing_reports.items())}
    return index
