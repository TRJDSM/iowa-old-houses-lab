"""Run one bounded, read-only loopback Safari coverage case."""
import argparse
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
import json
from pathlib import Path
import re
import runpy
import secrets
import shutil
import subprocess
import tempfile
import time

import numpy as np
from PIL import Image
from pyproj.enums import TransformDirection

from complement_clip import KEY47, KEY49, KEY67, WAVE, replay47, replay49, views
from feature_clip import MAY, CLARK, RECORD, REPLAY_VIEWER, examples, recorded
from lab_complement import Plane
from lab_clipping import COMPOSITION
from lab_coordinates import WEB, viewer_web
from pipeline import ROOT, read_json, run

SIZES = [(1280, 800, 1), (1280, 800, 2), (390, 844, 3)]
REQUEST = re.compile(r"([a-z0-9]+)/(\d{3,4}),/0/default\.jpg")
CAPTURES = {"edge-may", "edge-thirteenth", "edge-seam", "edge-margin", "edge-west", "edge-inset"}


def protected_trims(archive, planes):
    """Enclose all recorded PBX rectangles and the saved feature proxies."""
    bounds = {"73": [.008, .167, .043, .224], "63": [.15, .018, .15, .018]}
    fixed = {}
    for name, plane in planes.items():
        sheet = {"r": plane.region, "k": plane.mask}
        states = recorded(plane.key, archive, sheet, sheet)
        if not states or any("retained" not in row for row in states.values()):
            raise ValueError("The conservative fixed trim requires the complete archived PBX states")
        choices = [row["retained"] or {"x": 0, "y": 0, "w": 1, "h": 1} for row in states.values()]
        x, y, right, bottom = bounds[name]
        x = min(x, *(r["x"] for r in choices))
        y = min(y, *(r["y"] for r in choices))
        right = min(1, max(right, *(r["x"] + r["w"] for r in choices)))
        bottom = min(1, max(bottom, *(r["y"] + r["h"] for r in choices)))
        fixed[name] = {"pb": {"x": x, "y": y, "w": right-x, "h": bottom-y}}
    return fixed


def old_center(pixels):
    raster = read_json(WAVE + "sources.json")["1950"]
    e = raster["extent"]
    x, y = np.array([e["xmin"], e["ymax"]]) + np.array(pixels) * (
        np.array([e["xmax"] - e["xmin"], e["ymin"] - e["ymax"]]) / raster["size"])
    return list(reversed(WEB.transform(x, y, direction=TransformDirection.INVERSE)))


def case_spec(name, archive):
    geometric = None
    if name == "63-73":
        live = views((MAY, CLARK))
        archived_html = run("git", "cat-file", "blob", REPLAY_VIEWER)
        archived = {s["id"] + ":" + s.get("part", ""): s
                    for s in json.loads(re.search(r"const SHEETS=(.*?);", archived_html)[1])}
        planes = {n: Plane(key, archived[key].get("r", "full"), archived[key]["a"], archived[key].get("k"))
                  for n, key in (("63", CLARK), ("73", MAY))}
        if any(p.region != live[p.key].region or p.mask != live[p.key].mask for p in planes.values()):
            raise ValueError("The recorded and current crop or mask differ")
        layers = {n: {"key": p.key, "a": p.anchors, "k": p.mask} for n, p in planes.items()}
        features = [dict(row, owner="73" if row["key"] == MAY else "63") for row in examples()]
        north = read_json("data/controls/north-screen-01.json")["entries"]
        for n, plane in planes.items():
            obs = min((row for e in north if e["key"] == plane.key for row in e["observations"]),
                      key=lambda row: sum((p-.5)**2 for p in row["uv"]))
            features.append({"feature": f"{n} interior control", "owner": n, "provenance": obs["feature"],
                             "geometry": {"type": "Point", "coordinates": obs["uv"]}})
        center, zooms = [41.60584, -93.635], (15, 18)
        variants = {"untrimmed": {n: {"pb": None} for n in layers},
                    "fixed_conservative": protected_trims(archive, planes)}
    else:
        is_seam = name == "49-67"
        result = replay49(views((KEY49, KEY67))) if is_seam else replay47(views((KEY47,)))
        geometric = {k: v["coverage"] for k, v in result["variants"].items()}
        saved = result["proposed_masks"]
        layers = {n: {"key": p["key"], "a": p["anchors"]} for n, p in saved.items()}
        if is_seam:
            # Viewer order, 49 before 67. Base rectangles are in the two working raster frames.
            layers = {n: layers[n] for n in ("49", "67")}
            for n, (x, y, right, bottom), h in (
                ("49", (31, 30, 2355, 2781), 2811), ("67", (28, 32, 2345, 2788), 2817)
            ):
                layers[n]["k"] = [[u/2400, v/h] for u, v in
                                  ((x, y), (right, y), (right, bottom), (x, bottom))]
            variants = {"untrimmed": {n: {"pb": None} for n in layers},
                        "exact_partition": disabled_masks(result["exact_ownership_masks"]),
                        "saved_allowance": disabled_masks(saved)}
            center = old_center([2340, 1099])
        else:
            prior = read_json(COMPOSITION)["composition"]
            layers = {n: layers[n] for n in ("main", "inset", "s47")}
            for n in layers:
                layers[n]["k"] = prior[n]["k"] if n != "s47" else None
            variants = {"untrimmed": {n: {"pb": None} for n in layers}, "saved_margin": disabled_masks(saved)}
            center = old_center([1069, 1089])
        features = [{**row["feature"], "feature": row["feature"]["id"]} for row in result["features"]]
        zooms = (17, 20)
    geometry_basis = {"63-73": "Archived original anchors, viewer blob " + REPLAY_VIEWER,
                      "49-67": "Archived 49 similarity and 67 axis trial",
                      "47-65": "Sheet 47 original anchors and saved full-source linked 65 transforms"}
    return {"case": name, "geometry_basis": geometry_basis[name],
            "west_center": old_center([837, 1089]) if name == "47-65" else None,
            "layers": layers, "variants": variants, "features": features,
            "center": center, "geometric_coverage": geometric,
            "configs": [[w, h, d, [a, b, a]]
                        for w, h, d in SIZES for a, b in (zooms, zooms[::-1])]}


def disabled_masks(masks):
    if any(p["viewer_ring"] is None for p in masks.values()):
        raise ValueError("A replay mask is not encodable as one viewer ring")
    return {n: {"k": p["viewer_ring"], "pb": None} for n, p in masks.items()}


class Responses:
    """Allowlist exact cache hits or resize verified full JP2s in memory."""

    def __init__(self, cache, spec, archive):
        self.paths, self.payloads, self.records = {}, {}, {}
        self.layers = spec["layers"]
        self.exact = spec["case"] == "63-73"
        if self.exact:
            for identity, row in archive["sources"].items():
                n, w = identity.split("-")
                hit = cache["hit"]({"type": "https", "url": row["url"], "kind": "jpg"}, "jpg")
                if not hit or hit["sha256"] != row["sha256"]:
                    raise ValueError(f"Missing exact archived response {identity}. No equivalent 63/73 replay.")
                path = Path(hit["path"])
                with Image.open(path) as image:
                    self.add(f"{n}/{w},/0/default.jpg", path.read_bytes(), image.size,
                             "archived LOC JPEG", row["url"], row["sha256"])
        else:
            sources = read_json(WAVE + "sources.json")
            for source in {p["key"].split("-")[-1][:4] for p in self.layers.values()}:
                archived = sources[str(int(source))]
                for meta_path in cache["ROOT"].glob("*.json.meta"):
                    ident = json.loads(meta_path.read_text())["identity"]
                    if ident.get("type") == "archive" and ident.get("source") == archived["source"]:
                        hit = cache["hit"](ident, "jp2")
                        if hit and hit["sha256"] == archived["sha256"]:
                            self.paths[source] = Path(hit["path"]), archived
                            break
                if source not in self.paths:
                    raise ValueError(f"Missing verified cached original JP2 for Sheet {source}")

    def add(self, key, data, size, basis, source, digest):
        self.payloads[key] = data
        self.records[key] = {"sha256": sha256(data).hexdigest(), "bytes": len(data), "pixels": size,
                             "basis": basis, "source": source, "source_sha256": digest}

    def get(self, key):
        if key in self.payloads:
            return self.payloads[key]
        match = REQUEST.fullmatch(key)
        if self.exact or match is None:
            return None
        n, w = match.groups()
        width = int(w)
        if n not in self.layers or not (150 <= width <= 2400 and (width == 150 or width % 100 == 0)):
            return None
        source = self.layers[n]["key"].split("-")[-1][:4]
        other = next((k for k in self.records if k.split("/", 1)[1] == key.split("/", 1)[1]
                      and self.layers[k.split("/")[0]]["key"] == self.layers[n]["key"]), None)
        if other:
            self.payloads[key], self.records[key] = self.payloads[other], self.records[other]
            return self.payloads[key]
        path, archived = self.paths[source]
        with Image.open(path) as image:
            size = (width, round(width * image.height / image.width))
            thumb = image.resize(size, Image.Resampling.LANCZOS).convert("RGB")
            payload = BytesIO()
            thumb.save(payload, "JPEG", quality=92, subsampling=0)
        self.add(key, payload.getvalue(), size, "local JP2 derivative, Lanczos, JPEG q92 4:4:4",
                 archived["source"], archived["sha256"])
        return self.payloads[key]


def start_pages(spec, renderer, js):
    style = "<style>body{margin:0}iframe{border:0}#map{width:100vw;height:100vh}</style>"
    start = """<script>
let i=0, frame
const prior=new Map()
window.historyDiff=(key, values, odd)=>{
  if(!odd){if(!prior.has(key))prior.set(key,values);return null}
  const src=prior.get(key)
  if(!src || src.digest!==values.digest || src.bits.length!==values.bits.length)return null
  let xor=0, valuesChanged=0
  for(let j=0;j<src.bits.length;j++){
    if(Boolean(src.bits[j])!==Boolean(values.bits[j]))xor++
    if(src.bits[j]!==values.bits[j])valuesChanged++
  }
  return {reference:src.id,alphaXor:xor,alphaValuesChanged:valuesChanged}
}
function advance(){
  if(frame)frame.remove()
  if(i===6){document.body.textContent='Coverage verification complete';return}
  if(i%2===0)prior.clear()
  frame=document.createElement('iframe')
  const [w,h]=CONFIG[i]
  frame.width=w;frame.height=h;frame.src='sequence-'+i++;document.body.append(frame)
}
addEventListener('message',e=>{if(frame && e.origin===location.origin&&e.source===frame.contentWindow&&e.data==='done')advance()})
advance()
</script>""".replace("CONFIG", json.dumps(spec["configs"]))
    prefix = "<!doctype html><meta charset=utf-8><title>Historical coverage</title>" + style
    pages = {"":prefix + "<body>" + start}
    for i, conf in enumerate(spec["configs"]):
        config = {**spec, "sequence": i, "config": conf, "geometric_coverage": None}
        pages[f"sequence-{i}"] = (
            prefix + '<link rel="stylesheet" href="leaflet.css"><div id="map"></div>'
            + '<script>const CASE=' + json.dumps(config) + ';Object.defineProperty(window,"devicePixelRatio",'
            + '{value:CASE.config[2]})</script><script src="leaflet.js"></script><script>'
            + renderer + "\n" + js + "</script>")
    return {key: value.encode() for key, value in pages.items()}


def run_browser(spec, assets, responses, output, renderer, js, reserve):
    nonce = "/" + secrets.token_hex(16) + "/"
    pages = start_pages(spec, renderer, js)
    received, errors = {}, []
    limits = {"json": 128 * 1024, "png": 2 * 1024**2}

    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, *args):
            pass

        def reply(self, data, mime):
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Type", mime)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                             "style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self.path.startswith(nonce):
                self.send_error(404)
                return
            key = self.path[len(nonce):]
            if key in pages:
                self.reply(pages[key], "text/html")
            elif key in assets:
                self.reply(assets[key], "text/css" if key.endswith("css") else "application/javascript")
            else:
                data = responses.get(key)
                if data is None:
                    errors.append(f"Unavailable local response {key}")
                    self.send_error(404)
                else:
                    self.reply(data, "image/jpeg")

        def do_POST(self):
            if not self.path.startswith(nonce):
                self.send_error(404)
                return
            key = self.path[len(nonce):]
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if re.fullmatch(r"state-[0-5]-[0-2]\.json", key) and 0 < length <= limits["json"]:
                    if key in received:
                        raise ValueError("Repeated state")
                    state = json.loads(self.rfile.read(length))
                    with (output / "states.jsonl").open("a", encoding="utf-8") as journal:
                        journal.write(json.dumps({"state": key, "data": state}, separators=(",", ":")) + "\n")
                    received[key] = state
                elif key == "error" and 0 < length <= 2048:
                    errors.append(self.rfile.read(length).decode(errors="replace"))
                elif key.removesuffix(".png") in CAPTURES and key.endswith(".png") and 0 < length <= limits["png"]:
                    if shutil.disk_usage(output).free < reserve + limits["png"]:
                        raise ValueError("Output volume lost disk headroom")
                    (output / key).write_bytes(self.rfile.read(length))
                else:
                    raise ValueError("Unexpected browser output")
                self.reply(b"", "text/plain")
            except (ValueError, OSError) as exc:
                errors.append(str(exc))
                self.send_error(400)

    start = time.monotonic()
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.timeout = .5
        subprocess.run(["/usr/bin/open", "-a", "Safari",
                        f"http://127.0.0.1:{server.server_port}{nonce}"], check=True)
        try:
            while len(received) < 18 and not errors and time.monotonic() - start < 180:
                server.handle_request()
        except KeyboardInterrupt:
            errors.append("Interrupted. Completed states retained.")
    return received, errors, round(time.monotonic() - start, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("63-73", "49-67", "47-65"))
    parser.add_argument("--inspect", action="store_true", help="Check cache and geometry without launching Safari")
    parser.add_argument("--inset", action="store_true", help="Center the separate 47/65 inset corridor")
    args = parser.parse_args()
    if args.inset and args.case != "47-65":
        parser.error("--inset applies to 47-65")
    cache = runpy.run_path(str(ROOT / "scripts/lab-cache.py"))
    budget = 32 * 1024**2
    cache["guard"](budget)
    archive = read_json(RECORD)
    spec = case_spec(args.case, archive)
    if args.inset:
        # The recorded west cut passes around u=.12, v=.62 on the full-source inset.
        web = viewer_web(spec["layers"]["inset"]["a"], [.12, .62])
        spec["center"] = list(reversed(WEB.transform(*web, direction=TransformDirection.INVERSE)))
        spec["west_center"] = None
        spec["window"] = "inset"
    assets = {f"leaflet.{ext}": (cache["ROOT"] / "verify-45457" / f"leaflet.{ext}").read_bytes()
              for ext in ("js", "css")}
    for key, data in assets.items():
        if sha256(data).hexdigest() != archive["assets"][key.rsplit(".", 1)[1]]:
            raise ValueError(f"Cached {key} differs from archived asset")
    responses = Responses(cache, spec, archive)
    print(f"{args.case} | {len(responses.records)} exact JPEGs | {len(responses.paths)} verified JP2s", flush=True)
    if args.inspect:
        return 0
    if shutil.disk_usage(tempfile.gettempdir()).free < cache["RESERVE"] + budget:
        raise ValueError("Insufficient temporary volume headroom")
    html = (ROOT / "review.html").read_text()
    renderer = html[html.index("const SCV="):html.index("window.SHEETS_=")]
    js = (ROOT / "scripts/render_coverage.js").read_text()
    output = Path(tempfile.mkdtemp(prefix=f"oih-6c-{args.case}-"))
    print(output, flush=True)
    states, errors, seconds = run_browser(spec, assets, responses, output, renderer, js, cache["RESERVE"])
    version = subprocess.check_output(["/usr/libexec/PlistBuddy", "-c", "Print CFBundleShortVersionString",
                                       "/Applications/Safari.app/Contents/Info.plist"], text=True).strip()
    record = {**spec, "status": "complete" if len(states) == 18 and not errors else "incomplete",
              "browser_app_version": version, "renderer_sha256": sha256(renderer.encode()).hexdigest(),
              "assets": archive["assets"], "seconds": seconds, "errors": errors,
              "responses": responses.records, "states": states,
              "diagnostic_images": {p.name: sha256(p.read_bytes()).hexdigest() for p in output.glob("*.png")}}
    (output / "results.json").write_text(json.dumps(record, separators=(",", ":")) + "\n")
    print(f"{record['status']} | {len(states)}/18 states | {seconds:.2f} s | {errors}", flush=True)
    return 0 if record["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
