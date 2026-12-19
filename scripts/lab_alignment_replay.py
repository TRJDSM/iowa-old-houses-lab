"""Adapt preserved observations for the Sheet 27 and 28 numerical replays."""

from math import isclose

from lab_alignment import analyze_translation, point

SHEET27 = "data/controls/sheet27-corner-test-02.json"
SHEET28 = "data/controls/sheet28-rigid-test-02.json"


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


def replay_sheet28(record):
    from math import sqrt

    from lab_model_comparison import compare_alignment

    if (not isinstance(record, dict)
            or record.get("reference") != "oih-sheet28-study.json, 2400x2042 EPSG:3857 reference frame, 2017 parcels"
            or record.get("pointColumns") != [
                "feature", "historic_reference_px_approx", "modern_reference_px_approx", "partition"]
            or not isinstance(record.get("points"), list)):
        raise ValueError("Unrecognized Sheet 28 observations or reference frame")
    frame = {
        "id": "oih-sheet28-study.json / 2400 x 2042 reference raster",
        "kind": "raster", "unit": "px", "axes": ["right", "down"],
        "size": [2400, 2042], "convention": "shared-raster-pick",
    }
    roles = {"fit": "fit", "check": "evaluation"}
    dataset = {"source_frame": frame, "target_frame": frame, "fit": [], "evaluation": []}
    # The predecessor candidate record identifies these four as one block and parcel.
    east_block = {"7th/Park SE", "6th/Park SW", "7th/Chestnut NE", "6th/Chestnut NW"}
    for row in record["points"]:
        if not isinstance(row, list) or len(row) != 4:
            raise ValueError("Expected a Sheet 28 feature, two points and partition")
        feature, source, target, role = row
        if not isinstance(feature, str) or role not in ("fit", "check"):
            raise ValueError("Invalid Sheet 28 feature or partition")
        observation = {"id": feature, "source": source, "target": target}
        if feature in east_block:
            observation["group"] = "east block / parcel 1826668"
        elif feature.startswith("9th/Pleasant "):
            observation["group"] = "9th/Pleasant intersection"
        dataset[roles[role]].append(observation)
    report = compare_alignment(dataset)
    report["evaluation_status"] = "exploratory historical replay of the saved check split"
    report["limitations"] += [
        "The checks share an east-block parcel and a west intersection with fit observations.",
        "The saved coordinates are approximate. Replay uses the stored raster origin and pixel units.",
        "Ground accuracy, PBX visibility and neighboring seams remain outside this point replay.",
    ]

    def difference(calculated, archived):
        return {"calculated": calculated, "archived": archived, "difference": calculated - archived}

    def vector_difference(calculated, archived):
        return {"calculated": calculated, "archived": archived,
                "difference": [a - b for a, b in zip(calculated, archived, strict=True)]}

    # Open archived model outputs only after all transforms and scores are calculated.
    archived = {entry["type"]: entry for entry in record["models"]}
    models = report["models"]
    rmse = {}
    for name, model in models.items():
        old = archived["translation" if name.startswith("translation_") else name]
        rmse[name] = {
            role: difference(model[role]["after"]["rmse"], old[key])
            for role, key in (("fit", "fitRMSE"), ("evaluation", "checkRMSE"))
        }
    rigid = models["rigid"]["parameters"]
    matrix = [point(row) for row in record["transformRowVector"]]
    report["archive_comparison"] = {
        "rmse": rmse,
        "rigid": {
            "rotation_degrees_clockwise": difference(
                rigid["rotation_degrees_clockwise"], record["rotationDegreesClockwiseImage"]),
            "scale_ratio": difference(rigid["scale_ratio"], record["scale"]),
            "translation": vector_difference(rigid["translation"], point(record["translationPx"])),
            "rotation_row_vector": [
                vector_difference(a, b) for a, b in zip(rigid["rotation_row_vector"], matrix, strict=True)
            ],
        },
        "precision": {
            "stored_coordinates": "approximate; at most one decimal place",
            "hypothesis": "If all coordinates were rounded to the nearest 0.1 px, the baseline "
                          "RMSE could change by up to sqrt(2) * 0.1 px. The original inputs are unconfirmed.",
            "conditional_baseline_rmse_bound_px": sqrt(2) * 0.1,
        },
    }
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
