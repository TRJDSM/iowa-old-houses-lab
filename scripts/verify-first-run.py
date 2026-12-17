#!/usr/bin/env python3
"""Verify the 2026-12-17 historical evidence offline. Never import archived code."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "data/history/2026-12-17"
EARLY = "81f78cd51140e26450ddf9af5ee2d4f0234d90e5"
POLICY = "5af23ffbe66f0fb7295cbde5ebed9395d1d9836b"
RESCUE = "e48283ea8ef1ad4574a4400adc44e328164f36e7"
TRACKER = "data/placement-tracker.json"
S49 = "g02629190101:02629_01_1901-0049:"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_bytes())


def git_file(commit, path):
    return subprocess.check_output(["git", "show", commit + ":" + path], cwd=ROOT)


def index(tracker):
    rows = tracker["entries"]
    result = {e["key"]: e for e in rows}
    require(len(result) == len(rows) == 260, "Invalid tracker identity set")
    return result


def verify_files():
    sums = read(HISTORY / "sha256.json")
    for path, expected in sums.items():
        file = ROOT / path
        require(file.resolve().is_relative_to(ROOT) and not file.is_symlink(), path)
        require(sha256(file.read_bytes()).hexdigest() == expected, "Digest mismatch " + path)
    return sums


def verify_history():
    base, approved, merged = [index(json.loads(git_file(c, TRACKER))) for c in
                              (EARLY, POLICY, RESCUE)]
    old = index(read(HISTORY / "tracker-closeout.json"))
    interim = index(read(HISTORY / "tracker-interim.json"))
    require(base.keys() == old.keys() == interim.keys() == merged.keys() == approved.keys(),
            "Tracker key mismatch")
    delta = {k for k in old if old[k] != base[k]}
    require(len(delta) == 44 and all(base[k]["status"] == "unexamined" for k in delta),
            "Unexpected first-run delta")
    require(sum(interim[k] != base[k] for k in old) == 19, "Interim checkpoint")
    for k in old:
        require(interim[k] in (base[k], old[k]), "Interim conflict " + k)
        require(merged[k] == (old[k] if k in delta else approved[k]), "Merge conflict " + k)
        require(merged[k]["currentAnchors"] == approved[k]["currentAnchors"], "Anchor " + k)
    locks = json.loads(git_file(POLICY, "data/approved-anchors.json"))["approvals"]
    require(len(locks) == 10 and {x["key"] for x in locks} ==
            {k for k in merged if merged[k]["status"] == "approved"}, "Approval drift")
    require(merged[S49] == approved[S49] and old[S49]["status"] == "candidate_pending_review",
            "Historical Sheet 49 transition")
    return old, delta


def verify_reports(old, delta, sums):
    reg = read(HISTORY / "register.json")
    acq = read(HISTORY / "acquisitions.json")
    require(len(reg) == 149 and reg.keys() == acq["byKey"].keys(), "Register mismatch")
    reports = {}
    for item in acq["byKey"].values():
        name = item["report"]
        require(name in sums, "Missing report digest " + name)
        if name not in reports:
            reports[name] = read(ROOT / name)
    counts = Counter()
    east = set()
    seen = set()
    for name, report in reports.items():
        for region, metadata in report.get("sources", {}).items():
            require(metadata == acq["referenceBatches"][region], "GIS metadata " + region)
        for r in report.get("entries", [report]):
            k = r["key"]
            require(k not in seen, "Duplicate report key " + k)
            seen.add(k)
            if Path(name).name in ("east-screen-01.json", "east-screen-02.json", "source-187-01.json"):
                east.add(k)
            row, src, entry = reg[k], acq["byKey"][k], old[k]
            require(name == entry["report"] == src["report"], "Path " + k)
            require(r["status"] == entry["status"] == row["statusAtCloseout"], "Status " + k)
            require(r["anchorBefore"] == entry["originalAnchors"], "Original " + k)
            require(k == S49 or r["decision"] == entry["note"], "Decision " + k)
            for field in ("source", "sourcePixels", "sha256", "originalSHA256", "sourceSHA256"):
                require(r.get(field) == src.get(field), "Source metadata " + k)
            obs = r.get("observations", [])
            roles = Counter(o["role"] for o in obs)
            require(len(obs) == roles["fit"] + roles["holdout"], "Unknown role " + k)
            for role in ("fit", "holdout"):
                require(row[role] == roles[role], "Observation count " + k)
                counts[role] += roles[role]
            require(row["models"] == list(r.get("models", {})), "Model index " + k)
            require(row["relativeChecks"] == len(r.get("seams", [])), "Seam index " + k)
            counts["seams"] += row["relativeChecks"]
            counts["measured"] += bool(obs)
            counts["discarded"] += "discardedScreen" in r
            previews = row.get("comparisons", [])
            require(bool(previews) == ("sourcePixels" in r), "Preview coverage " + k)
            counts["withPreview"] += bool(previews)
            for preview in previews:
                rel = (HISTORY / preview).resolve().relative_to(ROOT).as_posix()
                require(rel in sums, "Missing preview " + preview)
    require(seen == set(reg) and east == delta, "Evidence coverage mismatch")
    require(counts == Counter(fit=209, holdout=192, measured=33, seams=91, discarded=11,
                              withPreview=147), "Unexpected evidence totals " + str(counts))
    print("149 attempts including 44 recovered entries.", dict(counts))


def check_code(destination):
    archive = read(HISTORY / "research-code.json")
    groups = ("scripts", "beforeEdits", "supportingSnippets")
    for group in groups:
        for name, item in archive[group].items():
            require(re.fullmatch(r"[A-Za-z0-9_-]+\.py", name), "Invalid file name")
            require(sha256(item["source"].encode()).hexdigest() == item["sha256"], name)
            compile(item["source"], name, "exec")
    print("Historical sources checked without execution.", {g: len(archive[g]) for g in groups})
    if destination:
        destination = destination.expanduser().resolve()
        require(not destination.is_relative_to(ROOT), "Extract outside the repository")
        destination.mkdir(exist_ok=False)
        for group in groups:
            folder = destination / group
            folder.mkdir()
            for name, item in archive[group].items():
                with (folder / name).open("xb") as f:
                    f.write(item["source"].encode())
        print("Extracted for inspection only. Some old modules write to the lab on import.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", type=Path, help="Optional new directory outside the lab for code review")
    args = parser.parse_args()
    sums = verify_files()
    old, delta = verify_history()
    verify_reports(old, delta, sums)
    check_code(args.extract)
    print(len(sums), "file hashes verified. Historical ten-approval reconciliation verified.")


if __name__ == "__main__":
    main()
