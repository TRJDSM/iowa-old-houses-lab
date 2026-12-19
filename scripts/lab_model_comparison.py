"""Compare fitted planar models on frozen point-pair partitions."""

from itertools import combinations

import numpy as np

from lab_alignment import (
    median_translation, score_group, score_residuals, signed_residual, validate_dataset, worst_regression,
)
from lab_transform import Transform, fit_least_squares_translation, fit_rigid, fit_similarity


def clockwise_sign(axes):
    """Multiplier from +x toward +y to physical clockwise in the declared frame."""
    x_points_right = axes[0] in ("right", "east")
    y_points_down = axes[1] in ("down", "south")
    return 1 if x_points_right == y_points_down else -1


def score_transform(rows, transform):
    if transform.angle == 0 and transform.scale == 1:
        shift = signed_residual(transform.source_pivot, transform.target_pivot)
        return score_group(rows, shift)
    linear = transform.rotation * transform.scale

    def residual_after(source, target, before):
        with np.errstate(over="ignore", invalid="ignore"):
            residual = ((np.asarray(target, dtype=float) - transform.target_pivot)
                        - (np.asarray(source, dtype=float) - transform.source_pivot) @ linear)
        return tuple(residual.tolist())

    return score_residuals(rows, residual_after)


def evaluation_tradeoffs(models):
    tradeoffs = []
    for (name, simpler), (other, flexible) in combinations(models.items(), 2):
        if (name, other) == ("translation_median", "translation_least_squares"):
            continue
        fit_a, eval_a = (simpler[role]["after"]["rmse"] for role in ("fit", "evaluation"))
        fit_b, eval_b = (flexible[role]["after"]["rmse"] for role in ("fit", "evaluation"))
        tolerance = 1e-12 * max(fit_a, fit_b, eval_a, eval_b)
        if fit_a - fit_b > tolerance and eval_b - eval_a > tolerance:
            worst = worst_regression([
                {"id": a["id"], "error_change": b["after_error"] - a["after_error"]}
                for a, b in zip(simpler["evaluation"]["measurements"],
                                flexible["evaluation"]["measurements"], strict=True)
            ])
            tradeoffs.append({
                "simpler": name, "more_flexible": other,
                "fit_rmse_change": fit_b - fit_a, "evaluation_rmse_change": eval_b - eval_a,
                "worst_evaluation_regression": worst,
            })
    return tradeoffs


def compare_alignment(dataset):
    """Fit from fit pairs alone and score every supplied role on identical rows."""
    roles = ("fit", "evaluation")
    if isinstance(dataset, dict) and "selection" in dataset:
        roles = ("fit", "selection", "evaluation")
    frame, partitions = validate_dataset(dataset, roles)
    pairs = [(row["source"], row["target"]) for row in partitions["fit"]]
    source, target = zip(*pairs)
    transforms = {
        "baseline": Transform(),
        "translation_median": Transform(target_pivot=median_translation(pairs)),
        "translation_least_squares": fit_least_squares_translation(source, target),
        "rigid": fit_rigid(source, target),
        "similarity": fit_similarity(source, target),
    }
    models = {}
    for name, transform in transforms.items():
        params = transform.parameters()
        params["rotation_degrees_clockwise"] = (
            clockwise_sign(frame["axes"]) * params["rotation_degrees_x_toward_y"])
        models[name] = {
            "parameters": params,
            **{role: score_transform(rows, transform) for role, rows in partitions.items()},
        }
    baseline = models["baseline"]
    bounds = baseline["fit"]["source_bounds"]
    support = {}
    for role, rows in partitions.items():
        group = baseline[role]
        support[role] = {key: group[key] for key in ("count", "source_bounds", "groups")}
        support[role]["outside_fit_bounds"] = sum(
            any(not lo <= coord <= hi for coord, lo, hi in
                zip(row["source"], bounds["min"], bounds["max"]))
            for row in rows
        )
    return {
        "ok": True,
        "frame": frame,
        "selection_status": "score only; no model selected" if "selection" in roles else "not supplied",
        "evaluation_status": "independence unverified",
        "models": models,
        "support": support,
        "shared_groups": [
            {"roles": [first, second], "groups": shared}
            for first, second in combinations(roles, 2)
            if (shared := sorted(set(support[first]["groups"]) & set(support[second]["groups"])))
        ],
        "evaluation_tradeoffs": evaluation_tradeoffs(models),
        "limitations": [
            "Bounds describe sampled source points. Even inside the fit bounds, support can be sparse.",
            "Shared features and reference registration can correlate errors across roles.",
            "Model scores alone do not establish ground accuracy or justify applying a correction.",
        ],
    }


def print_comparison(report):
    frame = report["frame"]
    print(f"{report['input']} | {frame['unit']} | axes {' / '.join(frame['axes'])}")
    print(f"Selection {report['selection_status']} | evaluation {report['evaluation_status']}")
    print("Model | rotation ° CW | scale | origin translation | role RMSE / median / max (worst increase vs baseline)")
    for name, model in report["models"].items():
        params = model["parameters"]
        tx, ty = params["translation"]
        print(f"{name} | {params['rotation_degrees_clockwise']:+.6f} | {params['scale_ratio']:.8f} | "
              f"({tx:+.4f}, {ty:+.4f})")
        for role in report["support"]:
            group = model[role]
            after, worst = group["after"], group["worst_regression"]
            increase = f"+{worst['increase']:.4f} at {worst['id']}" if worst else "none"
            print(f"  {role} {after['rmse']:.6f} / {after['median_error']:.6f} / "
                  f"{after['maximum_error']:.6f} ({increase})")
    for role, group in report["support"].items():
        bounds = group["source_bounds"]
        print(f"{role} | {group['count']} points | {bounds['min']} to {bounds['max']} | "
              f"{group['outside_fit_bounds']} outside fit bounds")
    for overlap in report["shared_groups"]:
        print(f"Shared groups ({', '.join(overlap['roles'])}) | {', '.join(overlap['groups'])}")
    for item in report["evaluation_tradeoffs"]:
        print(f"{item['more_flexible']} vs {item['simpler']} | "
              f"fit RMSE {item['fit_rmse_change']:+.6f} | "
              f"evaluation RMSE {item['evaluation_rmse_change']:+.6f}")
    if archive := report.get("archive_comparison"):
        print("Archive differences (calculated minus archived)")
        for model, metrics in archive["rmse"].items():
            print(f"  {model} | fit {metrics['fit']['difference']:+.6f} | "
                  f"check {metrics['evaluation']['difference']:+.6f}")
        print(f"  Rigid rotation {archive['rigid']['rotation_degrees_clockwise']['difference']:+.8f}° CW")
        print(f"  Rigid translation delta {archive['rigid']['translation']['difference']}")
    for limitation in report["limitations"]:
        print(f"- {limitation}")
