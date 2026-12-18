# Restored workstation

The December 17 recovery is complete. See [preservation history](../data/history/2026-12-17/README.md) for provenance. The original five external files also have independent Library copies per the operator. Keep that separation.

## Preflight from the full lab clone

Use the dedicated environment. A shallow clone can lack required historical objects.

```sh
cd ~/iowa-old-houses-lab
source ~/oih-env/bin/activate
git status -sb
git worktree list
git rev-parse HEAD
python scripts/lab-cache.py check
python scripts/lab-cache.py audit
node scripts/check-1901.cjs
python -m pip check
```

Compare with live lab main through the connector or git ls-remote origin refs/heads/main. A tracking branch may be stale. Run these after restoration or changes to tools/evidence.

```sh
python scripts/verify-first-run.py
python -m unittest discover -s tests
node tests/renderer.cjs
python scripts/first-run-summary.py
```

The offline verifier checks historical objects, evidence digests and recovered source syntax. It never establishes current imagery equivalence. Node checks viewer integrity, not browser appearance. The summary reads historical statuses only.

## Environment

Tested on Intel x86_64 Ventura 13.7.8, 8 GB, non-system CPython 3.14.11 and Node 24.24.0. Use this combination for reproduction. Other versions are unqualified. [requirements.txt](../requirements.txt) records installed versions, not wheel hashes or a portable binary lock. No new package needed. For a **new** environment only, after installation approval, use the same non-Apple Python build and an unused destination.

```sh
python3.14 -m venv ~/oih-env-new
source ~/oih-env-new/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python -c 'import ssl, certifi, numpy, shapely, pyproj; from PIL import features; assert features.check("jpg_2000") and features.check("jpg"); assert ssl.create_default_context().get_ca_certs(); print(certifi.where())'
```

Rerun tests and decode one known original. Retain a current trusted CA bundle. urllib uses the default SSL context, installing certifi alone does not select it. Never disable verification. Stop if compatible wheels are unavailable. Preserve known-good wheels and hashes outside Git when rebuilding. Use NumPy least squares/SVD and Shapely spatial indexing first. Consider SciPy sparse least squares with robust loss only once joint problems outgrow dense solves. Consider headless OpenCV only for a measured need such as repeated line extraction with labeled validation. Recheck Intel, Ventura, Python ABI, memory and wheel availability before seeking approval. Never change system Python.

## Source handling

- ~/oih-data/archives holds the three immutable original LOC ZIPs. OIH_ARCHIVE_DIR overrides this directory. Keep only these packages there.
- ~/oih-data/reference holds immutable oih-sheet28-study.json and oih-sherman-study.json. Keep metadata, dates, original extents and image bytes together. Additional private batches stay outside Git.
- ~/oih-cache or OIH_CACHE_DIR is regenerable storage. Use a separate directory outside source trees and Git. Store durable work in the lab.

```sh
python scripts/lab-cache.py status
python scripts/lab-cache.py scan 02629_01_1901-0049
python scripts/lab-cache.py scan g02629190101:02629_01_1901-0026:a
```

Audit resolves the baseline through all CSV inventories and ZIP directories without reading pixel payloads. It checks identity and metadata consistency. Extraction accepts a unique LOC stem, full scan ID or exact baseline placement key. It returns the entire unrotated JP2. Save the request key with the experiment. Placement parts share scan bytes but may have different regions, anchors and masks. Never infer from the sheet label. This adapter validates this edition's naming, not arbitrary LOC collections. Limits per member are 64 MiB and 80 million pixels. SHA-256, size and Pillow header dimensions are checked on write and hit. Decode the selected image before use. Inventory hashes protect against corruption relative to the trusted packages, not replacement of both payload and inventory. A changed identity selects another cache key. No automatic eviction.

For public HTTPS only, use `python scripts/lab-cache.py fetch 'https://tile.loc.gov/...' --kind jpg --max-mib 32` with an exact supported URL. No credentials. Hits reuse recorded bytes, not a freshness check. Verify response content, date, extent, CRS and dimensions independently. Bound GIS queries, check ID counts and truncation, and validate the image referenced by an export response separately. On failure use a known original or defer. No retry loops.

Keep 8 GiB minimum free on both Mac and cache volume, 12 GiB preferred, 6 GiB cache cap. Operator settings OIH_RESERVE_GIB and OIH_CACHE_GIB must never be loosened to evade a stop. Check before clusters, large writes and at closeout. The guard counts logical file sizes plus headroom. It cannot reserve space against unrelated writers. One cooperating writer holds .writer.lock across the cache. Stop if busy, partial, corrupt or over budget. Inspect for live processes and orphaned data/sidecar pairs. Remove only confirmed regenerable items with operator approval. Never use cache as sole evidence storage.
