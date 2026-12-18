"""Summarize stored evidence only. No fitting, tracker access or archived imports."""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from shapely.geometry import Point, Polygon

ROOT = Path(__file__).resolve().parents[1]
HISTORY = "data/history/2026-12-17/"


@lru_cache(maxsize=None)
def read(path):
    return json.loads((ROOT / path).read_text())


@lru_cache(maxsize=1)
def masks():
    return {s["id"] + ":" + s.get("part", ""):
            Polygon(s.get("k", [[0, 0], [1, 0], [1, 1], [0, 1]]))
            for s in read("data/baseline-1901.json")["sheets"]}


def summarize(key, path):
    report = read(path)
    entry, = [r for r in report.get("entries", [report]) if r["key"] == key]
    obs = entry.get("observations", [])
    ids = [o["parcelOID"] for o in obs if o.get("parcelOID") is not None]
    groups = [{o["parcelOID"] for o in obs if o.get("parcelOID") is not None
               and o["role"] == role} for role in ("fit", "holdout")]
    seams = entry.get("seams", [])
    outside = []
    for i, tie in enumerate(seams):
        excluded = [k for k, uv in ((key, tie["uv"]), (tie["neighbor"], tie["neighborUV"]))
                    if not masks()[k].covers(Point(uv))]
        if excluded:
            outside.append(dict(index=i, feature=tie["feature"], excluded=excluded))
    models = {}
    for name, model in entry.get("models", {}).items():
        worse = []
        for tie in seams:
            err = tie["errors_m"]
            if name in err and err[name] > err["original"]:
                worse.append([tie["neighbor"], tie["feature"], tie["kind"],
                              err["original"], err[name]])
        models[name] = dict(holdout_rmse_m=round(model["holdoutRMSE_m"], 3),
                            regressions=worse)
    return dict(key=key, report=path, historical_status=entry["status"],
                observations=len(obs), missing_parcel_ids=len(obs)-len(ids),
                repeated_ids=sorted(k for k, n in Counter(ids).items() if n > 1),
                shared_fit_holdout_ids=sorted(groups[0] & groups[1]),
                outside_observations=[o["feature"] for o in obs if not masks()[key].covers(Point(o["uv"]))],
                outside_seams=outside, seams=len(seams), models=models, decision=entry["decision"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keys", nargs="*", help="Exact placement keys including final colon or part")
    args = parser.parse_args()
    index = read(HISTORY + "acquisitions.json")["byKey"]
    if set(args.keys) - index.keys():
        parser.error("Unknown first-run placement key")
    rows = [summarize(k, index[k]["report"]) for k in args.keys or index]
    if args.keys:
        for row in rows:
            source = index[row["key"]]
            row["historical_source"] = dict(url=source.get("source"),
                                            pixels=source.get("sourcePixels"),
                                            sha256=source.get("sha256") or source.get("sourceSHA256"))
        result = rows
    else:
        measured = [r for r in rows if r["models"]]
        result = dict(entries=len(rows), measured=len(measured),
                      observations_without_id=sum(r["missing_parcel_ids"] for r in measured),
                      outside_observations=sum(len(r["outside_observations"]) for r in measured),
                      seams=sum(r["seams"] for r in measured),
                      seams_outside_static_mask={r["key"]: len(r["outside_seams"])
                                                 for r in measured if r["outside_seams"]},
                      with_seams=sum(bool(r["seams"]) for r in measured),
                      with_repeated_ids=sum(bool(r["repeated_ids"]) for r in measured),
                      fit_holdout_overlap={r["key"]: r["shared_fit_holdout_ids"]
                                           for r in measured if r["shared_fit_holdout_ids"]})
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
