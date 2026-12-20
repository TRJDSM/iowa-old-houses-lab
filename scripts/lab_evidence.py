"""Index saved evidence records without fitting, opening imagery or running research code."""

from collections import Counter, defaultdict
from ast import literal_eval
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
NETWORK = RENDERER + "network.json"
NETWORK_CONTEXT = {
    "manifest_commit": "014d812",
    "diagnostic_base": "ede9bb2c816710af64a533aa65401fc6bdb1bc43",
    "notes": RENDERER + "README.md",
    "method": "Saved Web Mercator to EPSG:26915 footprint calculation using then-current "
              "anchors and static masks before PBX. Contact includes boundary touches.",
}
DUPLICATES = {
    JOINT + "composition.json": (CONTROL + "sheet65c-joint-20261219.json", "composition", False),
    "docs/runs/linked-originals/47-masks.json": (CONTROL + "65-47-display.json", "masks", False),
    S73 + "plats.json": (S73 + "plat-sources.json", None, True),
}
REFERENCE_ONLY = {
    VERIFY + "safari.json": "Saved replay state and delivery metadata; point observations are indexed from points.csv.",
    JOINT + "delivery.json": "Saved byte and window equivalence metadata.",
    FOREST + "south-sources.json": "Saved scan identities and hashes before any historical working rotation.",
    S73 + "county.json": "Polk Atlas layer queries and response digests for the Sheet 73 study.",
    S73 + "plat-sources.json": "Auditor PDF references and cached digests; no newly read plat geometry.",
}
ADMINISTRATIVE = {
    FOREST + "lock.json": "Digest lock for the experimental design manifest.",
    "gidmap.json": "Assessor identifier lookup with no lab placement identities.",
}
RECOVERED_LABELS = {
    "73 and 80": (73, 80), "71b correction": ("71b",), "176 detail": (176,),
    "49 exploratory seams I": (49,), "49 exploratory seams II": (49,),
    "49 exploratory seams III": (49,), "49 coverage diagnostics": (49,),
    "49 metric cross-check": (49,),
    "65a minus 65c projected seam at shared crop fractions": ("65a", "65c"),
    "172, 176 and 183 corrected fits and image scales": (172, 176, 183),
}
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
    "docs/runs/20261220T065623Z-sheets-175-176-8a/README.md": tuple(
        f"g02629190102:02629_02_1901-{n:04d}:" for n in (175, 176)),
    "docs/runs/20261220T120248Z-sheets-156-165-166-8b/README.md": tuple(
        f"g02629190102:02629_02_1901-{n:04d}:" for n in (156, 165, 166)),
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
            for reference in {(None, label), (volume, label), (volume, label + part), (None, label + part),
                              (None, source), (None, key)}:
                self.references[reference].append(key)
        self.records = {}
        self.files = {}
        self.missing_reports = {}
        self.network = None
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
        return self.records[identity]

    def add_map_references(self, row):
        """Index measured historical overlaps as leads in the existing evidence inventory."""
        key = row["key"]
        records = []
        for edition, data in row["ordinary"].get("editions", {}).items():
            if data["regions"]:
                records.append(self.add(
                    f"data/{edition}/layers.json", "", "historical_map_overlap", [self.resolve(key)],
                    {"edition": edition, "union_pct": data["union_pct"], "regions": data["regions"]},
                    generation=f"imported_{edition}", role="exploratory static overlap"))
        return records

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
        result = {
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
        if self.network is not None:
            result["historical_network"] = self.network
        return result

    def placement(self, key):
        rows = []
        paths = set()
        for row in self.records.values():
            if key in row["keys"] or any(key in ref["candidates"] for ref in row["unresolved"]):
                rows.append({"match": "exact" if key in row["keys"] else "candidate_only", **row})
                paths.update(p["path"] for p in row["provenance"])
        result = {"current": self.current[key], "evidence": rows,
                  "pending_review": key in self.pending_originals
                  or self.current[key]["status"] == "candidate_pending_review",
                  "files": {path: self.files[path] for path in sorted(paths)}}
        if NETWORK in paths:
            result["historical_network_context"] = NETWORK_CONTEXT
        return result


def index_network(index, doc):
    seam_pairs = {tuple(row["keys"]) for row in index.records.values()
                  if row["category"] == "relative_seam" and len(row["keys"]) == 2
                  and not row["unresolved"]}
    groups = defaultdict(list)
    for label, neighbors in doc["reported_ties"].items():
        for i, peer in enumerate(neighbors):
            groups[tuple(sorted((label, peer)))].append(f"/reported_ties/{label}/{i}")
    exact_pairs = set()
    unique, unresolved = [], []
    unresolved_components = {}
    duplicate_pairs = 0
    for labels, locations in sorted(groups.items()):
        refs = [index.resolve(label) for label in labels]
        if all(ref["key"] for ref in refs):
            keys = tuple(sorted(ref["key"] for ref in refs))
            exact_pairs.add(keys)
            if keys in seam_pairs:
                relationship = "also_indexed_as_relative_seam"
                duplicate_pairs += 1
            else:
                relationship = "historical_network_only"
                unique.append(keys)
        else:
            relationship = "unresolved_placement"
            unresolved.append(refs)
        for location in locations:
            index.add(NETWORK, location, "historical_network_seam", refs,
                      {"labels": labels, "reconciliation": relationship},
                      generation=RENDERER.rstrip("/"), role="saved pair summary, no additional observation")
    for i, labels in enumerate(doc["static_components"]):
        refs = [index.resolve(label) for label in labels]
        unresolved_components.update((ref["reference"], ref) for ref in refs if not ref["key"])
        index.add(NETWORK, f"/static_components/{i}", "static_seam_component",
                  refs, {"members": labels},
                  generation=RENDERER.rstrip("/"), role="group joined by static-mask eligible ties")
    for group, row in doc["clusters"].items():
        core = [str(n) for n in literal_eval(group)]
        refs = [index.resolve(label) for label in core + row["outer"]]
        unresolved_components.update((ref["reference"], ref) for ref in refs if not ref["key"])
        index.add(NETWORK, f"/clusters/{group}", "geometric_contact_cluster",
                  refs,
                  {"core": core, **row}, generation=RENDERER.rstrip("/"),
                  role="pooled cluster contacts at zero grid metres; no individual edges inferred")
    for threshold in ("0", "10"):
        for i, labels in enumerate(doc[threshold]["approved_components"]):
            refs = [index.resolve(label) for label in labels]
            unresolved_components.update((ref["reference"], ref) for ref in refs if not ref["key"])
            index.add(NETWORK, f"/{threshold}/approved_components/{i}", "geometric_contact_cluster",
                      refs,
                      {"historically_approved_members": labels, "grid_metre_threshold": int(threshold)},
                      generation=RENDERER.rstrip("/"), role="historical footprint contact component")
    if index.selected is None:
        index.network = {
            **NETWORK_CONTEXT,
            "reported_pair_count": len(groups),
            "repeated_directional_entries": sum(map(len, groups.values())) - len(groups),
            "pairs_also_indexed_as_relative_seams": duplicate_pairs,
            "network_only_pairs": unique,
            "indexed_relative_seam_pairs_absent_from_network": len(seam_pairs - exact_pairs),
            "indexed_only_pairs": sorted(seam_pairs - exact_pairs),
            "unresolved_reported_pairs": unresolved,
            "unresolved_component_members": list(unresolved_components.values()),
            "historical_geometric_contact_counts": {
                threshold: doc[threshold]["summary"]["pairs"] for threshold in ("0", "10")
            },
        }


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
    elif path in (JOINT + "sources.json", S73 + "sources.json", UNIVERSITY + "south.json",
                  FOREST + "south-sources.json"):
        scan_refs = []
        for label, row in doc.items():
            if isinstance(row, dict):
                source_id = row.get("scan") or row.get("source")
                if isinstance(source_id, str) and source_id.startswith(VOL1 + ":"):
                    ref = index.resolve(source_id)
                    scan_refs.append(ref)
                    add(f"/{label}", "source_reference", [ref], row)
                elif re.fullmatch(r"(?:19\d{2}|20\d{2})(?:_\d{4}_nc)?", label) and "extent" in row:
                    add(f"/{label}", "reference_imagery", [], {"imagery_label": label, **row},
                        role="saved imagery acquisition, no placement identifier")
        for field in ("ids", "parcels"):
            if field in doc:
                add(f"/{field}", "parcel_reference", scan_refs, doc[field],
                    role="shared source batch, no independence implied")
    elif path in (S73 + "freeze.json", FOREST + "design.json"):
        add("", "validation_protocol", [index.resolve(key) for key in doc["keys"]],
            {k: doc[k] for k in ("id", "identity", "lineage", "roles", "rule") if k in doc},
            role="historically frozen, now exposed")
    elif path == "data/assessor-study-candidates.json":
        add("/source", "source_reference", [], {k: doc[k] for k in ("source", "boundsWgs84", "notes")})
        for i, row in enumerate(doc["records"]):
            add(f"/records/{i}", "assessor_lead", [], row,
                role="historical assessor pin; sheet unknown; not a verified corner")
    elif path == "data/history/2026-12-17/diagnostics.json":
        for i, row in enumerate(doc["samples"]):
            refs = [index.resolve(n) for n in RECOVERED_LABELS.get(row["context"], ())]
            add(f"/samples/{i}", "historical_diagnostic_trace", refs, row,
                role="recorded display precision; includes truncated, rejected and superseded results")
    elif path == FOREST + "houses.json":
        for name, row in doc.items():
            add(f"/{name}", "assessor_lead", [sheet(73)], {"hypothesis": name, **row},
                role="Sheet 73 comparison against assessor pin, roof proxy and candidate parcel")
    elif path == FOREST + "legacy.json":
        add("/sheet", "source_reference", [index.resolve(doc["sheet"]["id"])],
            {k: doc[k] for k in ("url", "sha256", "blob", "sheet", "sameEntry", "sameRenderer")},
            role="historical viewer snapshot")
        for i, pin in enumerate(doc["pins"]):
            add(f"/pins/{i}", "assessor_lead", [], {"lat_lon_year_address": pin},
                role="historical viewer pin; sheet unknown; not a verified corner")
    elif path == S73 + "diagnostics.json":
        for field in ("spans", "barFeet", "texture"):
            add(f"/{field}", "geographic_comparison", [sheet(73)], {field: doc[field]},
                role="exposed diagnostic; texture comparisons are between reference images")
        for field in ("forest", "washingtonSE"):
            for label, row in doc[field].items():
                add(f"/{field}/{label}", "geographic_comparison", [sheet(label)], {field: row},
                    role="exposed comparison in local ground feet")
        add("/washingtonNorth", "geographic_comparison", [sheet(80)], doc["washingtonNorth"],
            role="exposed reference pixels and rival edge candidate")
    elif path == S73 + "county.json":
        for layer, row in doc.items():
            add(f"/{layer}", "parcel_reference", [sheet(73)], {"layer_id": layer, **row},
                role="reference batch used in Sheet 73 study")
    elif path in (S73 + "plat-sources.json", S73 + "plats.json"):
        for plat, row in doc.items():
            add(f"/{plat}", "plat_reference", [sheet(73)], {"plat_id": plat, **row},
                role="Auditor plat reference in Sheet 73 study")
    elif path == JOINT + "neighbors.json":
        for label, row in doc.items():
            comparison = re.fullmatch(r"(original|translation) 65c minus 47 (NW|NE) alley", label)
            if comparison:
                add(f"/{label}", "relative_seam", [sheet("65c"), sheet(47)],
                    {"feature": f"{comparison[2]} alley", "trial": comparison[1], "delta_EN_ft": row},
                    role="historical neighbor comparison")
            else:
                labels = re.findall(r"(?<!\w)(?:65[ac]|66|67)(?!\w)", label)
                add(f"/{label}", "geographic_comparison", [sheet(n) for n in labels],
                    {"label": label, "values": row}, role="saved diagnostic")
    elif path == JOINT + "vertex-audit.json":
        add("", "geographic_comparison", [sheet("65a"), sheet("65c")], doc,
            role="historical vertex-audit variant, separate from the saved composition")
    elif path == FOREST + "trial.json":
        add("/63", "geographic_comparison", [sheet(63)], doc,
            role="historical trial anchors")
    elif path == JOINT + "delivery.json":
        for label, row in doc.items():
            add(f"/{label}", "source_reference", [sheet(label)], row, role="saved byte comparisons")
    elif path == VERIFY + "safari.json":
        add("/states", "source_reference", [sheet(63), sheet(73)],
            {"recorded_states": len(doc["states"])}, role="replay metadata for saved probes")
    elif path == JOINT + "render-log.json":
        for scenario, states in doc.items():
            labels = sorted({int(layer[0]) for state in states for layer in state[2]})
            add(f"/{scenario}", "clipping_observation", [sheet(n) for n in labels],
                {"scenario": scenario, "states": states}, role="saved Safari layer and PBX states")
    elif path == S73 + "browser.json":
        for i, state in enumerate(doc["states"]):
            labels = sorted({row["n"] for row in state["rows"]})
            add(f"/states/{i}", "clipping_observation", [sheet(n) for n in labels], state,
                role="saved Safari pixel probes and scratch variant measurements")
    elif path in NOTES:
        add("", "research_lead", [index.resolve(n) if isinstance(n, str) and ":" in n else sheet(n) for n in NOTES[path]],
            {"scope": "study narrative; linked for manual follow-up"}, role="unstructured")
    else:
        return False
    return True


def build_index(root, paths, selected=None, *, read_json=None):
    tracker_path = "data/placement-tracker.json"
    registries = {path: (root / path).read_bytes() for path in (tracker_path, CATALOG)}
    def read(path, raw):
        return json.loads(raw) if read_json is None else read_json(path)

    tracker = read(tracker_path, registries[tracker_path])
    history = read(CATALOG, registries[CATALOG])["byKey"]
    index = EvidenceIndex(tracker, history, selected)
    network_doc = None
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
        record = {"disposition": "unresolved"}
        try:
            raw = registries[path] if path in registries else source.read_bytes()
            record["sha256"] = hashlib.sha256(raw).hexdigest()
            if path in metadata:
                record["disposition"] = ("archived_code_unread" if path.endswith("research-code.json")
                                         else "registry_or_manifest")
            elif path in ("data/1891/coverage-1901.json", "data/1957/crosswalk.csv"):
                record.update(disposition="immutable_overlap_snapshot",
                              reason="Historical lookup using the original viewer and edition cutoff")
            elif path.startswith(("data/1891/", "data/1957/")):
                record.update(disposition="historical_reference_metadata",
                              reason="Joined by the offline reference engine using stable region identities")
            elif path in ADMINISTRATIVE:
                record.update(disposition="administrative", reason=ADMINISTRATIVE[path])
            elif path.startswith(VERIFY + "bench/") or path in (
                    VERIFY + "decisions.csv", "docs/runs/20261220T0245Z-east-5f/synthetic.json",
            ):
                record.update(disposition="synthetic_benchmark", reason="Simulated validation cases or scores")
            elif suffix == ".md":
                adapter(index, path, None)
                record["disposition"] = "indexed"
            else:
                if suffix == ".csv":
                    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
                    doc = list(reader)
                    record["schema"] = reader.fieldnames
                elif suffix in (".json", ".geojson"):
                    doc = read(path, raw)
                    record["schema"] = list(doc)[:8] if isinstance(doc, dict) else type(doc).__name__
                else:
                    doc = None
                if path == NETWORK:
                    network_doc = doc
                elif path in DUPLICATES:
                    other, field, subset = DUPLICATES[path]
                    target = read(other, (root / other).read_bytes())
                    canonical = target[field] if field else target
                    expected = {key: canonical[key] for key in doc} if subset else canonical
                    if doc == expected:
                        pointer = f"/{field}" if field else ""
                        record.update(disposition="duplicate", duplicate_of=other,
                                      duplicate_record=pointer, exact_subset=subset)
                        if subset:
                            adapter(index, path, doc)
                    else:
                        record["reason"] = "Previously duplicated fields differ from their canonical record"
                elif doc is not None and adapter(index, path, doc):
                    if path in REFERENCE_ONLY:
                        record.update(disposition="reference_only", reason=REFERENCE_ONLY[path])
                    else:
                        record["disposition"] = "indexed"
        except (OSError, TypeError, ValueError, KeyError, IndexError, AttributeError) as exc:
            record.update(disposition="error", error=f"{type(exc).__name__}: {exc}")
        index.files[path] = record
    if network_doc is not None:
        try:
            index_network(index, network_doc)
            index.files[NETWORK]["disposition"] = "indexed"
        except (TypeError, ValueError, KeyError, IndexError, SyntaxError) as exc:
            index.files[NETWORK].update(disposition="error", error=f"{type(exc).__name__}: {exc}")
    for registry in (index.current, history):
        for key, entry in registry.items():
            report = entry.get("report")
            if report and report not in index.files:
                index.missing_reports.setdefault(report, set()).add(key)
    index.missing_reports = {path: sorted(keys) for path, keys in sorted(index.missing_reports.items())}
    return index
