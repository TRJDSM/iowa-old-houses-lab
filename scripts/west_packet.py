"""Create a private comparison ZIP for the 182/183 join. No uploads, fitting or map writes."""
import argparse
import hashlib
import importlib
import io
import json
from pathlib import Path
import tempfile
import zipfile

from PIL import Image

import lab_inventory
cache = importlib.import_module("lab-cache")
ROOT = Path(__file__).resolve().parents[1]


def scan(index, number):
    ident = index[f"g02629190102:02629_02_1901-{number:04d}"]
    with zipfile.ZipFile(cache.ARCHIVES / ident["archive"]) as archive:
        data = archive.read(ident["member"])
    if hashlib.sha256(data).hexdigest() != ident["sha256"]:
        raise ValueError(f"Sheet {number} failed archive verification")
    with Image.open(io.BytesIO(data), formats=["JPEG2000"]) as image:
        if image.size != (ident["width"], ident["height"]):
            raise ValueError("Scan size mismatch")
        if image.width >= 4800:
            image.reduce = 1
        image.load()
        rgb = image.convert("RGB")
        rgb.thumbnail((2400, 3200), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        rgb.save(out, "JPEG", quality=95, subsampling=0)
    return out.getvalue(), dict(source=ident["source"], original_sha256=ident["sha256"],
                                dimensions=rgb.size, region="full")


def local_images(specs):
    wanted = {spec["sha256"]: year for year, spec in specs.items()}
    images = {}
    for meta in cache.ROOT.glob("*.json.meta"):
        if meta.is_symlink() or meta.stat().st_size > 65536:
            continue
        try:
            record = json.loads(meta.read_text(encoding="utf-8"))
        except (ValueError, UnicodeError):
            continue
        if not isinstance(record, dict) or record.get("kind") not in ("jpg", "jpeg"):
            continue
        year = wanted.get(record.get("sha256"))
        if year:
            hit = cache.hit(record["identity"], record["kind"])
            if hit and hit["sha256"] == specs[year]["sha256"]:
                images[year] = Path(hit["path"])
    return images


def aerial(year, spec, local, fetch):
    path = local.get(year)
    if path is None:
        if not fetch:
            return None
        # Use the original image request directly, never an expired temporary GIS link.
        url = spec["url"].removesuffix("&f=json") + "&f=image"
        path = Path(cache.fetch(url, "jpg", 5)["path"])
    if cache.digest(path) != spec["sha256"]:
        raise ValueError("reference bytes differ from the recorded export")
    with Image.open(path, formats=["JPEG"]) as im:
        if im.size != (spec["width"], spec["height"]):
            raise ValueError("reference dimensions differ")
        # Fixed pixel window on the verified east export. Preserve its exact outer edges.
        box = (1080, 760, 2330, 1810)
        extent = spec["extent"]
        dx = (extent["xmax"] - extent["xmin"]) / im.width
        dy = (extent["ymax"] - extent["ymin"]) / im.height
        bounds = [extent["xmin"] + box[0]*dx, extent["ymax"] - box[3]*dy,
                  extent["xmin"] + box[2]*dx, extent["ymax"] - box[1]*dy]
        out = io.BytesIO()
        im.crop(box).convert("RGB").save(out, "PNG")
    return out.getvalue(), dict(original_sha256=spec["sha256"], pixels_ltrb=box,
                                bounds_3857=bounds, source=spec["url"])


def new_reference(year):
    """Separate acquisition. Never reuse the old export's extent or fingerprint."""
    from urllib.parse import urlsplit
    import math

    if year not in ("1930", "1950"):
        raise ValueError("Unexpected layer")
    bounds = (-10420698, 5100001, -10419630, 5100898)
    size = (2136, 1794)
    host = "ortho.gis.iastate.edu"
    url = (f"https://{host}/arcgis/rest/services/ortho/ortho_{year}/ImageServer/exportImage"
           f"?bbox={','.join(map(str, bounds))}&bboxSR=3857&imageSR=3857"
           f"&size={size[0]},{size[1]}&format=jpg&f=json")
    meta = cache.fetch(url, "json", 1)
    doc = json.loads(Path(meta["path"]).read_text(encoding="utf-8"))
    if (doc["width"], doc["height"]) != size:
        raise ValueError("Incorrect export dimensions")
    e = doc["extent"]
    crs = e["spatialReference"]
    if crs.get("latestWkid", crs.get("wkid")) not in (3857, 102100):
        raise ValueError("Incorrect export projection")
    edges = [float(e[k]) for k in ("xmin", "ymin", "xmax", "ymax")]
    if not all(math.isfinite(x) and abs(x - b) <= .5 for x, b in zip(edges, bounds)):
        raise ValueError("Unexpected geographic coverage")
    href = doc["href"]
    if urlsplit(href).hostname != host:
        raise ValueError("Unexpected image host")
    if href.startswith("http://"):
        href = "https://" + href[7:]
    cache.check_url(href)
    result = cache.fetch(href, "jpg", 5)
    path = Path(result["path"])
    with Image.open(path, formats=["JPEG"]) as im:
        if im.size != size:
            raise ValueError("Image does not match geographic metadata")
        im.load()
        low, high = im.convert("L").getextrema()
        if low == high:
            raise ValueError("Uniform image")
    return path.read_bytes(), dict(source=url, bounds_3857=edges, dimensions=size,
                                   acquisition="separate ISU export", metadata_sha256=meta["sha256"])


def build(fetch=False, aerials_only=False):
    cache.guard(32 * cache.MIB)
    controls = json.loads((ROOT / "data/controls/east-screen-02.json").read_text(encoding="utf-8"))
    specs = {year: controls["sources"]["east"]["aerials"][year] for year in ("1930", "1950")}
    local = local_images(specs)
    records = {}
    errors = {}
    if not aerials_only:
        index = lab_inventory.inventory(cache.ARCHIVES)
        for number in (182, 183):
            records[f"sheet-{number}.jpg"] = scan(index, number)
    for year, spec in specs.items():
        try:
            print(year, "checking local imagery", flush=True)
            item = aerial(year, spec, local, fetch and not aerials_only)
            if not item and aerials_only and fetch:
                print(year, "requesting local area from ISU", flush=True)
                data, info = new_reference(year)
                records[f"aerial-{year}.jpg"] = data, info
                continue
        except (OSError, ValueError, TypeError, KeyError, SyntaxError) as exc:
            # Keep the failure useful without exporting private paths or URLs.
            message = type(exc).__name__
            if getattr(exc, "code", None):
                message += " HTTP " + str(exc.code)
            elif isinstance(exc, ValueError) and not isinstance(exc, json.JSONDecodeError):
                message += " " + str(exc)[:90]
            elif getattr(exc, "reason", None):
                message += " " + type(exc.reason).__name__
            errors[year] = message
            print(year, message)
            item = None
        if item:
            records[f"aerial-{year}.png"] = item
        else:
            print(year, "aerial omitted")
    filename = "Aerials-182-183.zip" if aerials_only else "Sheets-182-183.zip"
    path = Path(tempfile.mkdtemp(prefix="sanborn-")) / filename
    with zipfile.ZipFile(path, "x") as z:
        for name, (data, info) in records.items():
            info["sha256"] = hashlib.sha256(data).hexdigest()
            z.writestr(name, data)
        if aerials_only:
            z.writestr("status.json", json.dumps({"errors": errors, "included": sorted(records)}))
        z.writestr("sources.json", json.dumps({k: v[1] for k, v in records.items()}, indent=2))
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Allow at most two missing ISU aerial exports")
    parser.add_argument("--reveal", action="store_true", help="Select the completed ZIP in macOS Finder")
    parser.add_argument("--aerials-only", action="store_true",
                        help="Skip both scans and use a new bounded export if --fetch is set")
    args = parser.parse_args()
    packet = build(args.fetch, args.aerials_only)
    print(packet)
    if args.reveal:
        import subprocess
        subprocess.run(["open", "-R", str(packet)], check=True)
