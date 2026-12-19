"""Adapt the preserved Sheet 27 observations to the translation engine."""

from math import isclose

from lab_alignment import analyze_translation, point

SHEET27 = "data/controls/sheet27-corner-test-02.json"


def replay_sheet27(record):
    if (not isinstance(record, dict)
            or record.get("reference") != "oih-sheet28-study.json 2400 x 2042 EPSG:3857 2017 parcel geometry"
            or record.get("columns") != ["block", "corner", "historicPixel", "modernPixel", "partition"]
            or not isinstance(record.get("points"), list)):
        raise ValueError("Unrecognized Sheet 27 observations or reference frame")
    frame = {
        "id": "oih-sheet28-study.json / 2400 x 2042 reference raster",
        "kind": "raster", "unit": "px", "axes": ["right", "down"],
        "size": [2400, 2042], "convention": "shared-raster-pick",
    }
    roles = {"fit": "fit", "check": "evaluation"}
    dataset = {"source_frame": frame, "target_frame": frame, "fit": [], "evaluation": []}
    for row in record["points"]:
        if not isinstance(row, list) or len(row) != 5:
            raise ValueError("Expected a Sheet 27 block, corner, two points and partition")
        block, corner, source, target, role = row
        if (not isinstance(block, str) or not block.strip()
                or corner not in ("NW", "NE", "SW", "SE") or role not in ("fit", "check")):
            raise ValueError("Invalid Sheet 27 block, corner or partition")
        dataset[roles[role]].append({
            "id": f"{block} {corner}", "group": block, "source": source, "target": target,
        })

    report = analyze_translation(dataset)
    report["evaluation_status"] = "exploratory historical replay of the saved check split"
    report["limitations"] += [
        "Fit points cluster on the northern block edge. Check points lie farther south and share two fit blocks.",
        "The archival method excluded freeway-altered western blocks and used approximate 2017 parcel picks.",
        "Historical continuity, outward seams, PBX visibility and ground accuracy remain unverified by this replay.",
    ]

    for field, calculated in (
        ("shiftPx", report["translation"]),
        ("fitRMSEPx", (report["fit"]["before"]["rmse"], report["fit"]["after"]["rmse"])),
        ("checkRMSEPx", (report["evaluation"]["before"]["rmse"], report["evaluation"]["after"]["rmse"])),
    ):
        archived = point(record.get(field))
        matches = all(isclose(a, b, rel_tol=0, abs_tol=1e-9) for a, b in zip(calculated, archived))
        report.setdefault("archive_comparison", {})[field] = {
            "calculated": calculated, "archived": archived, "matches": matches,
        }
        report["ok"] &= matches
    return report


def print_translation(report):
    frame = report["frame"]
    unit = frame["unit"]
    print(report["input"])
    print(f"{frame['id']} | {unit} | axes {' / '.join(frame['axes'])}")
    print(f"Translation {tuple(report['translation'])} {unit} | baseline (0, 0)")
    print(f"Evaluation | {report['evaluation_status']}")
    for role in ("fit", "evaluation"):
        group = report[role]
        bounds = group["source_bounds"]
        print(f"\n{role.capitalize()} | {group['count']} points | source bounds {bounds['min']} to {bounds['max']}")
        for metric in ("rmse", "median_error", "maximum_error"):
            before, after = (group[state][metric] for state in ("before", "after"))
            print(f"  {metric.replace('_', ' ')} {before:.6f} → {after:.6f} {unit}")
        worst = group["worst_regression"]
        if worst:
            print(f"  Worst regression +{worst['increase']:.6f} {unit} | {worst['id']}")
        else:
            print("  No individual regression")
        print(f"  Point | signed residual before → after | error before → after ({unit})")
        for row in group["measurements"]:
            print(f"  {row['id']} | {row['before_residual']} → {row['after_residual']} | "
                  f"{row['before_error']:.6f} → {row['after_error']:.6f}")
    if report["shared_groups"]:
        print("\nGroups in both splits | " + "; ".join(report["shared_groups"]))
    for field, comparison in report.get("archive_comparison", {}).items():
        verdict = "matches" if comparison["matches"] else "differs"
        print(f"Archive {field} | {comparison['calculated']} {verdict} {comparison['archived']}")
    for limitation in report["limitations"]:
        print(f"- {limitation}")
