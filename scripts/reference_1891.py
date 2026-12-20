"""Read-only 1891 reference lookup for the 1901 lab. Requires existing Shapely."""
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MASK = [[0,0],[1,0],[1,1],[0,1]]
def merc(lon, lat):
    return (6378137 * math.radians(lon),
            6378137 * math.asinh(math.tan(math.radians(lat))))

def key(sheet):
    return sheet["id"] + ":" + (sheet.get("part") or "")

def polygon(rings):
    p = Polygon(rings[0], rings[1:])
    if not p.is_valid or p.is_empty or p.area <= 0:
        raise ValueError("Invalid footprint")
    return p

def footprint(sheet):
    a,b,c = [merc(lon,lat) for lat,lon in sheet["a"]]
    return polygon([[(a[0]+u*(b[0]-a[0])+v*(c[0]-a[0]),
                      a[1]+u*(b[1]-a[1])+v*(c[1]-a[1]))
                     for u,v in (sheet.get("k") or DEFAULT_MASK)]])

def load(root):
    paths = ["review.html","data/placement-tracker.json","data/approved-anchors.json",
             "data/1891/layers.json","data/1891/masks.geojson","data/1891/validation.csv"]
    contents = {p:(root/p).read_bytes() for p in paths}
    def j(p): return json.loads(contents[p])
    html=contents["review.html"].decode("utf-8")
    def const(name):
        return json.loads(re.search(r"const "+name+r"=(.*?);",html).group(1))
    sheets=const("SHEETS")
    tracker=j(paths[1]); lock=j(paths[2])
    entries={e["key"]:e for e in tracker["entries"]}
    assert len(sheets)==len(entries)==len({key(s) for s in sheets})==260
    assert set(entries)=={key(s) for s in sheets}
    assert all(entries[key(s)]["currentAnchors"]==s["a"] for s in sheets)
    assert all(entries[a["key"]]["currentAnchors"]==a["anchors"] for a in lock["approvals"])
    layers=j(paths[3]); masks=j(paths[4])["features"]
    slug={l["slug"]:l["page"] for l in layers}
    scores={r["page"]:r for r in csv.DictReader(contents[paths[5]].decode().splitlines())}
    regions={l["page"]:{"id":l["id"],"method":l["method"],"mask":l["masked"],
              "controls":l["count"],
              "median_held_out_ft":float(scores[l["page"]]["median_held_out_ft"]) if scores[l["page"]]["median_held_out_ft"] else None,
              "max_held_out_ft":float(scores[l["page"]]["max_held_out_ft"]) if scores[l["page"]]["max_held_out_ft"] else None} for l in layers}
    shapes={slug[f["properties"]["layer"]]:polygon([[merc(*p) for p in ring] for ring in f["geometry"]["coordinates"]]) for f in masks}
    assert len(layers)==68 and len(shapes)==65
    assert set(shapes)=={p for p,l in regions.items() if l["mask"]}
    assert sum(l["controls"] for l in regions.values())==318
    union=unary_union(list(shapes.values()))
    def overlap(s):
        geom=footprint(s); area=geom.area
        hits={p:100*geom.intersection(g).area/area for p,g in shapes.items() if geom.intersects(g)}
        return {"union_pct":round(100*geom.intersection(union).area/area,4),
                "regions_pct":{p:round(x,4) for p,x in sorted(hits.items(),key=lambda item:-item[1]) if x>0}}
    result={key(s):{"status":entries[key(s)]["status"], **overlap(s)} for s in sheets}
    # Full Map intentionally uses rollback anchors for selected entries.
    rollback=json.loads(re.search(r"window\.SHEETS_=SHEETS\.map\(s=>\{const a=(\{.*?\})\[",html).group(1))
    for s in sheets:
        if key(s) in rollback:
            result[key(s)]["full_map_override"]=overlap({**s,"a":rollback[key(s)]})
    margin=const("margin47"); linked=const("drawing65")
    for s in sheets:
        if s["id"].endswith("-0047"):
            result[key(s)]["revised_only_override"]=overlap({**s,"k":margin["s47"]})
        if s["id"].endswith("-0065") and s.get("part") in ("a","c"):
            i=("a","c").index(s["part"])
            result[key(s)]["revised_only_override"]=overlap({**linked[i],"k":margin[("main","inset")[i]]})
    return {"input_sha256":{p:hashlib.sha256(b).hexdigest() for p,b in contents.items()},
            "limitations":["Static mask intersection in Web Mercator area. Overlap is not geographic accuracy or proof of visible ink.",
                           "Three 1891 regions have no mask. Zero indicates no measured intersection with the other 65.",
                           "Historical region scores are leave-one-point-out consistency measures, not independent survey validation.",
                           "Do not copy anchors automatically; compare identified historical features."],
            "counts":{"placements":len(result),"positive_overlap":sum(v["union_pct"]>0 for v in result.values()),
                      "at_least_half":sum(v["union_pct"]>=50 for v in result.values())},
            "placement_lookup":result,"regions_1891":regions},shapes

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key",help="Exact 1901 placement ID including part/final colon")
    parser.add_argument("--point",nargs=2,type=float,metavar=("LON","LAT"))
    args=parser.parse_args()
    report,shapes=load(ROOT)
    if args.key:
        row=report["placement_lookup"][args.key]
        report["placement_lookup"]={args.key:row}
    if args.point:
        p=Point(*merc(*args.point))
        report["point"]={"lon_lat":args.point,"mask_hits":[name for name,shape in shapes.items() if shape.covers(p)]}
        report.pop("placement_lookup")
    print(json.dumps(report,indent=2,allow_nan=False))

if __name__=="__main__":
    main()
