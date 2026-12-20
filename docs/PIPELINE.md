# Local 1901 pipeline

Run these in Terminal with the existing lab environment. The commands use local
files and tools, so they work with Codex closed and the network disconnected.
The workstation guide covers archive and cache paths, environment overrides
and separate Git preflight.

```sh
cd ~/iowa-old-houses-lab
~/oih-env/bin/python -B scripts/pipeline.py audit
~/oih-env/bin/python -B scripts/pipeline.py status
~/oih-env/bin/python -B scripts/pipeline.py inspect 'g02629190101:02629_01_1901-0047' ''
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_pipeline.py'
```

Append `--json` to any pipeline command for structured stdout. Pass the exact
source ID and part as separate arguments. Use `''` for an unsplit sheet.

- `audit` runs the cache readiness guard, verifies archive inventory metadata
  against the baseline, and runs the Node viewer integrity checker. It runs all
  three checks and exits 1 if any fail. It needs the local archive ZIPs, Node on
  PATH and the historical Git objects used by the viewer checker. This scope
  covers disk and cache readiness, archive metadata and viewer integrity.
  It does not hash all cached or archived imagery or open a browser.
- `status` reports tracker counts, first-run index coverage and resource
  readings. Pending review includes changed candidates and unchanged originals
  queued for review. Use `audit` to verify integrity and resource readiness.
- `inspect` reports the tracker entry and approval record separately from the
  first-run summary. The current report path can point to newer research.
  Missing first-run coverage appears as `null` in JSON. Unknown exact keys
  exit 1. Sheet 47's repository approval is still unrecorded at `9568cd7`.

## Offline 1891 and 1957 references

From the lab root with the existing Python environment:

```sh
~/oih-env/bin/python -B scripts/pipeline.py reference
~/oih-env/bin/python -B scripts/pipeline.py reference --output ~/oih-results/historical-reference-phase8.json
~/oih-env/bin/python -B scripts/pipeline.py reference --key 'g02629190102:02629_02_1901-0165:'
~/oih-env/bin/python -B scripts/pipeline.py reference --point -93.600 41.590
~/oih-env/bin/python -B scripts/pipeline.py reference --area -93.602 41.587 -93.598 41.592 --json
~/oih-env/bin/python -B scripts/pipeline.py evidence 'g02629190102:02629_02_1901-0165' '' --json
```

Reports use longitude before latitude. Use `--edition 1891` or
`--edition 1957` to limit a query. Add `--json` for the detailed result on
standard output or use a new `--output` path outside Git for an atomic JSON
file. The legacy `scripts/reference_1891.py` command keeps its collection,
`--key` and `--point` JSON interface. The pipeline uses metadata only, with
one Shapely index per edition for a collection run. [Phase 8 integration results](runs/20261220T130847Z-historical-reference/README.md)

Match via the edition, volume and layer ID. Each region also has a slug,
a selected session ID and a printed page label. In a placement row,
`ordinary` uses the current anchors and source crop, `full_map` applies
the viewer's rollback anchors where present, and `revised_1901` reports
actual membership and the separate Sheet 47 and linked 65a/65c geometries.
`same_as: ordinary` refers to the measured ordinary footprint.
The linked 65 layers use the full scan coordinate frame. Each placement
footprint intersects its unrotated image rectangle with its polygon mask
before projection. Dynamic PBX and rendered content are unmeasured.

The denominator is the static placement footprint, or the query rectangle
for an area query. Each hit reports its own share. `union_pct` measures the
union of every positive-area intersection. `candidate_union_pct` measures
the union of qualifying region intersections only. The archived 1891 cutoff
is positive union overlap. The archived 1957 cutoff is at least 1% from an
individual region. 1957 hits below 1% appear in the detailed result with
`candidate: false`. A point query includes mask boundaries. Missing masks
and unsupported or invalid geometry are listed with their source identities.
An empty intersection gives no evidence about ungauged areas or visible ink.

Region records keep control coordinates, transformation, scores, image links,
registration and session provenance. Source-volume records preserve archive
hashes, mosaic dates, publication information and attribution. SHA-256
digests of the local metadata are included. A blank score remains null,
with a reason such as a three-point affine fit, a thin plate spline, or
a missing archived score. The dimensionless conditioning check uses an
isotropically centered and scaled affine design for the full set and each
eligible omission. Condition at least 100 and maximum withheld error at
least 100 ft are screening flags. Rank deficiency has its own flag. The
imported scores measure leave-one-control-out consistency in approximate
ground feet. The 1957 point notes are empty. Shared registration sources,
historical changes, and differences between the dated mosaics and session
metadata leave absolute accuracy and individual feature identity unresolved.

The collection report compares current ordinary results with immutable
archived snapshots using their own cutoffs and rounding. The consolidated
batch records per-placement results and a shared region catalog in
`collection.json`, adds overlapping maps to the evidence inventory, and
lists coverage and investigation reports in `research-queue.md`. The existing
checkpoint manifest fingerprints code and metadata. Start a new directory for
the consolidated batch, and resume only with that manifest.

The 1891 and 1957 mosaics are optional Library recoveries. For a future local
copy, store assembled files under `~/oih-data/reference/1891/` and
`~/oih-data/reference/1957/`, outside Git and the original 1901 ZIP directory.
Verify the assembled file hashes before windowed reading. The existing archive
and disk reserve checks apply. [1891 recovery](../data/1891/README.md#source-and-recovery),
[1957 recovery](../data/1957/README.md#offline-recovery),
[1957 mosaic hashes](../data/1957/sources.json)

## Offline collection batch

From the lab root, run the complete collection into a new results directory.

```sh
~/oih-env/bin/python -B scripts/pipeline.py batch --output ~/oih-results/phase7-full
```

To run a subset, repeat `--key` for each exact placement. For an unsplit
sheet the final colon is part of the key.

```sh
~/oih-env/bin/python -B scripts/pipeline.py batch --output ~/oih-results/phase7-subset --key 'g02629190102:02629_02_1901-0165:'
```

Open `research-queue.md` in the chosen directory. `collection.json` holds
compact per-placement measurements and evidence paths, unordered neighbor
pairs and collection coverage. For a Terminal summary of that file, use
the existing Python environment.

```sh
~/oih-env/bin/python -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))["summary"], indent=2))' ~/oih-results/phase7-full/collection.json
```

Ctrl-C stops the active run. Resume with the same directory. The manifest
restores its original exact-key selection, including for subset runs.

```sh
~/oih-env/bin/python -B scripts/pipeline.py batch --resume --output ~/oih-results/phase7-full
```

Checkpoints are immutable placement, pair and complementary-case JSON files.
Only one process writes to a run directory at a time. Before reusing results,
the command checks the revision, code and evidence bytes, archive inventory
metadata, Sheet 28 study bytes, software versions and exact keys. It verifies
each reused record's digest. A mismatch requires a fresh output directory.
A failed diagnostic is saved with its error and yields a nonzero final exit.
After addressing the source of a failure, start a new directory to retry it
and keep the original for diagnosis. An interruption before the manifest is
written requires a new output directory.

The batch checks the cache guard and output disk reserve, runs the viewer
integrity check and disables PROJ network access. It works sequentially with
ZIP inventories, verified viewer geometry and saved control, seam and clipping
adapters. The Sheet 27 and 28 replays share the saved study grid and check
three JPEG headers. Batch processing extracts no archived scans, decodes no
full-resolution pixels and opens no browser. Use the explicit Phase 6C commands
below for supported rendered cases.

Each category distinguishes observed static measurements, exploratory
historical replays, unresolved identities, unsupported formats and execution
failures. Placement-level geography reports current-anchor discrepancies
where supported. The separate historical-grid category scores saved Sheet 27
and 28 states. Pair coverage includes all current static footprint
intersections and indexed exact pair leads touching the selection. A
contact-only link is a geometric lead. Point and normal-only seam errors
remain separate. For a subset, the report keeps outside peers in pairs and
the evidence inventory is collection-wide.

The queue allows an entry to appear under each relevant issue. Tracker and
approval records govern its status. Absolute scores, seam comparisons,
geometric contact and clipping describe different evidence. A supported
static footprint gives no collection-wide estimate of rendered visibility or
building retention. Archived model scores never select a placement.
Use the [Phase 7 report](runs/20261220T0647Z-offline-7/README.md) for the
five proposed Phase 8 entries and their next measurements.

## Static clipping

```sh
~/oih-env/bin/python -B scripts/pipeline.py clip 'g02629190101:02629_01_1901-0047' ''
~/oih-env/bin/python -B scripts/pipeline.py clip 'g02629190102:02629_02_1901-0162' '' --json
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_clipping.py'
```

The command checks viewer integrity using the existing offline Node validator.
Original dimensions come from local ZIP inventories without opening imagery.
Historical response dimensions describe the saved IIIF acquisition. Missing
dimensions appear as unknown or `null`.

Crop bounds use the requested IIIF region and nominal outer pixel edges. Server
rounding and the current response dimensions are unknown. Masks use normalized
coordinates in the unrotated returned crop. JSON includes the vertices,
retained fractions of the crop and full source, and the retained length of each
crop edge. Cut edges and lost area identify places worth inspecting. Saved
first-run picks show point exclusions separately for the selected sheet and
the other end of a seam tie. These checks leave feature extents and legibility
unknown.

The separate Revised 1901 exception reports Sheet 47's margin and the linked
65 main and inset layers where applicable. The 65a/65c part crops and the
full-source Revised layers use different coordinate frames. The 49/67
complementary trial appears separately as unapplied evidence. The command
reports PBX overrides where encoded and links to relevant saved Safari
evidence. Ordinary first-load PBX trim, current rendered visibility, and
building coverage remain unknown.

## Collection screening

Omit `--key` for the whole collection. For a subset, repeat `--key` with an
exact placement key, including the final colon for unsplit sheets. Screening
reads each required JSON file and the archive inventory once. It runs the
viewer validator once, then screens the selected placements sequentially.
The command reads metadata and saved controls. It opens no image payloads.

```sh
cd ~/iowa-old-houses-lab
REPORT="$HOME/oih-results/screen-$(date -u +%Y%m%dT%H%M%SZ)-$$.json"
~/oih-env/bin/python -B scripts/pipeline.py screen --output "$REPORT"
~/oih-env/bin/python -B -c 'import json,sys; r=json.load(open(sys.argv[1])); print(r["revision"]); print(json.dumps(r["summary"],indent=2))' "$REPORT"
~/oih-env/bin/python -B -c 'import hashlib,json,pathlib,sys; r=json.load(open(sys.argv[1])); assert r["ok"] and r["scope"]=="collection" and len({p["key"] for p in r["placements"]})==len(r["placements"])==260; assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h for p,h in r["input_sha256"].items()); print("260 records; working-tree file hashes verified")' "$REPORT"
```

The report is compact JSON. The terminal prints totals only. Append `--json`
to emit the aggregate summary as JSON. The report records the input revision,
SHA-256 digests of the actual local inputs and a digest of the parsed archive
inventory metadata. The latter covers metadata and never hashes JP2 payloads.
The verification command above checks the report count and all recorded file
hashes against the current checkout.

A completed report with per-placement failures is still saved and the command
exits 1. A prerequisite or output failure exits 1 before publication. Press
Ctrl-C to interrupt and rerun the same command if the report was never
published. The metadata-only run restarts from the beginning. A completed
report is published atomically and preserved, so choose a new path for a retry.

Repeated points are counted by exact placement key and saved UV. Seam records
with identical endpoints in opposite directions share one identity. Counts of
distinct records do not establish evidence independence. Clipping proportions
and excluded picks are screening findings. Rendered visibility, geographic
error and building coverage require separate evidence.

## Saved evidence inventory

```sh
cd ~/iowa-old-houses-lab
~/oih-env/bin/python -B scripts/pipeline.py evidence
~/oih-env/bin/python -B scripts/pipeline.py evidence --json
~/oih-env/bin/python -B scripts/pipeline.py evidence 'g02629190101:02629_01_1901-0073' '' --json
~/oih-env/bin/python -B scripts/pipeline.py evidence 'g02629190102:02629_02_1901-0232' a --json
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_evidence.py'
```

The command inventories Git-tracked structured files and links selected study
notes. It reads working-tree bytes and records the checked-out revision and
file SHA-256 digests. It never opens imagery or executes research code.
Collection JSON reports category coverage, categories of missing evidence,
unresolved identities, and file dispositions. Individual JSON includes the
current tracker entry, exact and candidate-only records, and each record's
historical status, role, generation, file and selector where available.
JSON selectors use slash-separated fields and zero-based array positions.
CSV selectors use physical line numbers. A blank selector means the whole file.

The adapters index selected fields in known schemas. File dispositions include
`indexed`, `duplicate`, `reference_only`, `synthetic_benchmark`,
`administrative` and `unresolved`. Duplicate comparisons use exact parsed
contents or an explicitly recorded subset. Reference-only files can contribute
links and source metadata. An `error` denotes a read or schema failure and exits 1. Some
historical model outputs are linked at the comparison level. Parcel IDs and
reference batches retain their original lineage and do not certify a control.
Unknown placement references remain unresolved.

The saved Volume 1 map table supplies adjacency leads. The street-to-sheet
search index supplies leads across both volumes, without an asserted
transcription lineage or a Volume 2 adjacency table. A sheet-only lead can
name multiple disjoint parts, such as 232a–g. Each candidate is retained and
none is counted toward exact coverage. Street index and map leads are not
precise sheet footprints or evidence of overlap.

Exact payloads in the same recorded frame are consolidated, with roles and
historical statuses retained in provenance. The inventory leaves near matches
and observations in different frames separate. Historical training and
validation groups are exploratory for future work. A record counted as newly
recognized was not indexed at that evidence level by Phase 3. New recognition
does not imply new field research or independence.

Assessor pins are historical leads. The collection counts unlocated pins
without choosing sheets from coordinates. The Forest study's explicit
Sheet 73 comparisons retain its candidate parcel, roof proxy and rival
identification. Recovered diagnostic traces retain the saved text and
display precision, including superseded output. Traces without explicit
sheet labels remain unlocated. Source manifests distinguish exact scan
identities from aerial years, county layer IDs and plat IDs.

The historical network compares unordered reported seam pairs with the
set of exact pairs in indexed seam records. Reciprocal entries retain both
source locations. A match records the same pair, without adding a measured
observation. Static seam components and geometric contact clusters retain
membership as saved. Cluster membership does not imply every possible pair
is a contact. Geometric contacts reflect the historical mask and anchor
snapshot before PBX. Historical index-map leads and saved renderer
observations retain their own categories.

## Translation and residuals

```sh
cd ~/iowa-old-houses-lab
~/oih-env/bin/python -B scripts/pipeline.py translate --sheet27
~/oih-env/bin/python -B scripts/pipeline.py translate --sheet27 --json
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_alignment.py'
```

Use `translate --input PATH [--json]` for other compatible datasets. Relative
paths resolve from the lab checkout. The command reads only its input JSON and
writes the report to stdout. Invalid data exits 1. A Sheet 27 archive mismatch
also exits 1 and includes the calculated report with its comparison.

### Point-pair input

```json
{
  "source_frame": {"id": "local grid A", "kind": "cartesian", "unit": "m", "axes": ["east", "north"]},
  "target_frame": {"id": "local grid A", "kind": "cartesian", "unit": "m", "axes": ["east", "north"]},
  "fit": [{"id": "corner A", "group": "north block", "source": [10, 12], "target": [13, 10]}],
  "evaluation": [{"id": "corner B", "group": "south block", "source": [32, 21], "target": [34, 20]}]
}
```

- Frame objects must match exactly. The frame ID identifies the shared origin,
  orientation, scale and CRS where applicable. Declare axis directions in x, y
  order, with x right, left, east or west and y up, down, north or south.
  Cartesian coordinates use one linear unit on both axes. Supported units are
  `m`, `cm`, `mm`, `km`, `ft`, `us-ft`, `in` and `yd`. Supply a verified
  Cartesian plane. Longitude/latitude degrees are incompatible.
- A raster uses `"kind": "raster"`, `"unit": "px"`, `"axes": ["right", "down"]`
  and `"size": [width, height]`. Set `"convention": "center-index"` for zero-based
  center coordinates (fractional values allowed through the outer edges), or
  `"outer-edge"` for continuous coordinates measured from the top-left edge.
  The `"shared-raster-pick"` convention supports legacy picks inside
  `[0, width) × [0, height)` measured on the same grid with a documented common
  sampling convention. Its absolute center offset can be unspecified because
  a common offset cancels in differences. Unknown or mixed conventions require
  verified conversion before analysis.
- Each split requires at least one pair of finite numeric x, y points in that
  frame. Source is the unchanged position and target is the reference position.
  Use distinct observation IDs and coordinate pairs across the dataset. The
  optional `group` string identifies a block or related feature group. Shared
  group labels appear in the report. Callers supply frozen splits and evidence
  of correspondence and independence. One pair identifies a translation
  mathematically, with spatial support limited to the sampled positions.

### Mathematics and reuse

In [lab_alignment.py](../scripts/lab_alignment.py), `displacement` returns target
minus source. `median_translation` takes fitting pairs alone and takes the
ordinary median of each component separately. The unchanged baseline is a zero
vector. The after residual is target minus the translated source, computed as
the baseline residual minus the fitted shift. `euclidean_error` gives the
length of a signed residual. `error_metrics` reports the square root of the mean
squared lengths, their median and their maximum. `worst_regression` reports the
largest positive change in individual radial error and its ID, or null. Ties
use the first observation in input order. Each split includes its own metrics,
source bounds and individual measurements.

The model comparison below reuses the same signs, metrics and point-pair
validation. Both commands take coordinates already in the declared frame.

### Sheet 27 replay

The adapter uses the archived historic and modern picks in the shared
2400 × 2042 reference raster, with six original `fit` rows and six `check`
rows. It calculates **(−22, +2) px** from the fit rows and then compares the
shift and RMSEs with the archive using an absolute tolerance of 1e-9 px.

| Original group | RMSE before → after | Median before → after | Maximum before → after |
| --- | ---: | ---: | ---: |
| Fit (6) | 22.431 → 2.550 | 22.192 → 1.707 | 24.739 → 4.472 |
| Check (6) | 22.004 → 3.937 | 22.170 → 2.699 | 23.537 → 7.071 |

All errors are reference-raster pixels. The shift and four RMSEs match the
archived values within tolerance. All 12 individual errors decreased.
The fit locations occupy x = 1310–1798, y = 224–225. The check locations
occupy x = 1484–1798, y = 542–744. Two block labels occur in both groups,
and the western freeway-altered blocks were excluded from the original
experiment. The historical checks are exploratory. The replay leaves
shared parcel-reference bias, property-scale ground accuracy, outward joins,
and rendered building coverage unresolved.

## Rigid and similarity comparison

```sh
cd ~/iowa-old-houses-lab
~/oih-env/bin/python -B scripts/pipeline.py align --sheet28
~/oih-env/bin/python -B scripts/pipeline.py align --sheet28 --json
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_transform.py'
```

Use `align --input PATH [--json]` with the point-pair contract above. Supply at
least three fit pairs with two-dimensional geometric support and at least one
evaluation pair. An optional nonempty `selection` array uses the same observation
format. IDs and coordinate pairs must be unique across all roles. Every model
receives only `fit` observations for estimation. The command scores selection and
evaluation as supplied and makes no model or placement selection. When a dataset
cannot support the full comparison, the command exits 1 with the reason.

### Fits and coordinate conventions

[lab_transform.py](../scripts/lab_transform.py) implements these models.

| Model | Fit criterion |
| --- | --- |
| Baseline | Identity, equivalent to zero displacement. |
| Median translation | Median x and y displacements separately. This minimizes the sum of absolute component residuals and preserves the Phase 5A method. |
| Least-squares translation | Mean x and y displacements. This minimizes the sum of squared radial residuals with orientation and scale fixed. |
| Rigid | Center both point sets and fit rotation by SVD of their cross covariance. Set the scale ratio to one. |
| Similarity | Use the same rotation and estimate one positive scale. In centered native units the scale is the sum of the cross-covariance singular values divided by the source sum of squares. |

Rigid and similarity normalize centered coordinates during fitting and restore
native units in the output. They reject coincident controls, rank-deficient or
ill-conditioned cross covariance (second singular value at most 1e-12 of the
first), and correspondences whose unconstrained orthogonal fit is a reflection.
This requires support on two axes even where a proper rotation might be solvable
from a line. A fit can still extrapolate poorly outside sampled blocks.

A transform maps a row vector `p` as `(p - source_pivot) @ R * scale + target_pivot`.
The fitted pivots are the point-set centroids for rotation and similarity. The
equivalent origin-based form is `p @ R * scale + translation`. The engine scores
in centered coordinates. Positive native angles turn +x toward +y, clockwise
in x-right/y-down pixels and counterclockwise in east/north coordinates. The
report gives both the native angle and its clockwise equivalent. A common
pixel-origin offset preserves rotation and scale but changes the origin-based
translation for a rotated or scaled model. Keep the declared raster convention.
`a.then(b)` applies `a` first, then `b`, in one frame. `inverse()` swaps pivots,
negates the angle and takes the reciprocal scale.

The text report shows fitted parameters and group error summaries. JSON also
includes per-point signed residuals and errors, baseline-relative individual
regressions, shared labels across roles, and evaluation points outside the fit
bounding rectangle. A tradeoff is reported when a more flexible model reduces
fit RMSE but increases evaluation RMSE relative to a simpler model. Both changes
must exceed 1e-12 times the largest of the four RMSE values in the comparison.

### Sheet 28 replay and discrepancies

The [saved experiment](../data/controls/sheet28-rigid-test-02.json) supplies four
fit and five check pairs in 2400 × 2042 reference-raster pixels. The check scores
are exploratory. The [predecessor candidates](../data/controls/sheet28-candidates.json)
identify a shared east-block parcel across fit and check, with observations
stored as UV and lon/lat. The saved raster replay uses its own approximate
pixel pairs, including two additional fit picks. Three of the five check
points are outside the fit bounding rectangle.

| Model | Calculated fit RMSE (px) | Calculated check RMSE (px) | Fit / check delta from archive (px) |
| --- | ---: | ---: | ---: |
| Baseline | 7.634461 | 7.615117 | −0.005784 / +0.011726 |
| Median translation | 4.575478 | 5.761076 | Separate Phase 5A comparator |
| Least-squares translation | 4.529073 | 5.509310 | +0.020051 / +0.014488 |
| Rigid | 3.024031 | 3.893391 | +0.011151 / +0.007077 |
| Similarity | 1.507377 | 4.105289 | −0.007281 / +0.016483 |

The archive labels its translation comparison without specifying the estimator.
Least squares is closer to both archived RMSEs than the median result. The fit
computes **0.60251524° clockwise** for rigid versus **0.59947307°** archived
(+0.00304217°). Rigid origin translation is **(+10.011376, −21.672780) px**,
about **(+0.056802, −0.056540) px** from the archive. Rigid increases the
6th/Park SW fit error by 1.818 px from baseline. It reduces error at all five
check points. Similarity uses scale **0.99185688** and reduces fit RMSE by
1.516653 px relative to rigid, while increasing check RMSE by 0.211898 px.

The unchanged baseline discrepancy is confirmed and independent of the fitting
algorithm. The saved raster columns are labeled approximate and show at most
one decimal place. If both ends of every pair were rounded to the nearest
tenth pixel, their displacement could change by up to 0.1 px per axis. The
triangle inequality then bounds the baseline RMSE change by 0.141422 px.
Both observed baseline discrepancies are inside that bound. Rounding is a
plausible explanation. The inspected numerical evidence does not establish
the exact original raster inputs or the cause of the discrepancy. The CLI
reports archive deltas after calculation and treats a completed replay as
successful even when archived values differ.

### Extension points

Prepare a common geographic plane with [lab_coordinates.py](../scripts/lab_coordinates.py)
and the [coordinate contract](METHOD.md#coordinate-contract) before fitting in
ground-related units. Propagate picking and reference uncertainty on frozen
groups around the fitted transform, and use point/group deletion to check
leverage. For neighboring seams, evaluate signed vectors or perpendicular
offsets at corresponding features under both placements. Record seam reference
quality and [visibility](METHOD.md#visibility-and-bounded-browser-verification)
alongside the measured offsets. The Sheet 28 seam summary remains archival
evidence and was outside this numerical replay.

## Geographic residuals

```sh
cd ~/iowa-old-houses-lab
~/oih-env/bin/python -B scripts/pipeline.py geo --sheet27
~/oih-env/bin/python -B scripts/pipeline.py geo --sheet28
~/oih-env/bin/python -B scripts/pipeline.py geo --sheet28 --json
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_geographic.py'
```

The command reads the saved reference at
`~/oih-data/reference/oih-sheet28-study.json`. Use `--reference PATH` for another
copy of that export. It checks the study identity, source service metadata,
returned grids and embedded JPEG headers without decoding the displayed
image. Missing or inconsistent evidence produces a diagnostic and exit 1.
Run with local PROJ networking disabled (`PROJ_NETWORK=OFF`).

### Reference grid and methods

The export was created on December 16, 2026 at 22:41 UTC against frozen
baseline `0366f58`. The Iowa State GIS Facility 1930s, 1950s, and 2023–2025
aerials each returned 2400 × 2042 JPEGs on one grid. Their extent declares
Esri WKID 102100 with latest WKID 3857. The returned outer edges in west,
south, east, north order are approximately
`[-10423734.487735, 5098866.924844, -10421897.698468, 5100429.726378]`.
The returned x edges sit about 0.0088 Web Mercator units farther out than
requested on each side. The reader uses the actual returned edges. All 577
expected unique feature IDs are present in the saved Iowa Parcels 2017
export in EPSG:4326. The aerials establish the common raster grid in this
replay. The selected reference corners come from parcel geometry.

[ReferenceRaster](../scripts/lab_coordinates.py) converts North-up
EPSG:3857 raster points using x-right, y-down and the returned outer edges.
Supply an `outer-edge` convention for continuous positions measured from
the upper-left edge or `center-index` for zero-based center indices.
For a crop-local point, provide its verified crop origin in full-raster
edge pixels. The converter adds that origin, adds half a pixel per axis
for center indices, then normalizes by width and height separately. It
returns WGS84 as longitude, latitude and EPSG:26915 as easting, northing.
Viewer anchor pairs are latitude, longitude and converted separately.

[lab_geographic.py](../scripts/lab_geographic.py) scores precomputed pixel
predictions without performing a metric-space fit. For each unchanged
or predicted point, it projects that point and the corresponding target
individually to NAD83 / UTM zone 15N. Residuals are target minus prediction,
positive east and north. Radial errors are UTM grid distances. JSON
includes per-feature vectors, radial errors, improvements, RMSE, median,
maximum and worst individual regression by role. It also records a WGS84
ellipsoidal geodesic cross-check for one baseline pair in each scenario
and the PROJ operation in use. A reported operation accuracy is a datum
operation metadata value, separate from positional uncertainty of the
parcels. No correction to the pixel transforms is made.

Metres convert to international feet at exactly 0.3048 m per foot. The
observed radial bins are 0–2, over 2–5, over 5–10, over 10–20 and over 20 ft.
They describe sampled discrepancies. Correlated features, shared parcel
registration, approximate line picks, changed historical parcels, and
unsampled geography limit inference. Historical evaluation remains
exploratory. Ground property accuracy, seams and rendered visibility are
unresolved. See the [reliability assessment](RELIABILITY.md).

### Verified replay and remaining frame uncertainty

**Sheet 27.** All three archived anchor changes independently reproduce
the saved pixel translation of (−22, +2) on the returned grid. A translation
cannot identify the absolute half-pixel origin. The integer picks do not
document whether historic and modern labels each refer to centers or
continuous edge coordinates. The command reports both common-origin
scenarios and both mixed-origin scenarios explicitly. The ranges below
describe only these four scenarios.

| Role | Baseline RMSE | Median translation RMSE |
| --- | ---: | ---: |
| Fit (6) | 12.603–13.110 m (41.347–43.011 ft) | 1.456–1.529 m (4.778–5.017 ft) |
| Check (6) | 12.391–12.830 m (40.653–42.094 ft) | 2.046–2.500 m (6.711–8.203 ft) |

**Sheet 28.** The archived rotation and translation reproduce the recorded
anchor changes when interpreted as continuous edge coordinates. The
maximum coordinate mismatch is below 4e-9 px, versus about 0.0053 px with
center-index encoding. Six predecessor UV and parcel lon/lat pairs
independently corroborate this grid. Four are check pairs and two are
fit pairs. Substituting their more precise saved coordinates in a separate
diagnostic reproduces the archived baseline and archived-transform rigid
RMSEs to within 5e-10 px. This confirms the recorded rounding explains
those RMSE deltas. The geographic replay continues to use only the
original Phase 5B pixel fits and approximate replay observations.

| Model | Fit RMSE | Check RMSE |
| --- | ---: | ---: |
| Baseline | 4.360 m (14.304 ft) | 4.352 m (14.277 ft) |
| Median translation | 2.614 m (8.577 ft) | 3.293 m (10.805 ft) |
| Least-squares translation | 2.588 m (8.490 ft) | 3.149 m (10.333 ft) |
| Rigid | 1.731 m (5.679 ft) | 2.225 m (7.301 ft) |
| Similarity | 0.863 m (2.833 ft) | 2.347 m (7.700 ft) |

Rigid improves all five saved check errors relative to baseline. Similarity
improves fitting RMSE further and raises check RMSE by 0.122 m relative to
rigid. Its worst check regression from baseline is 0.666 m (2.184 ft) at
8th/Pleasant SW. At 7th/Chestnut NE, the baseline measures 2.0055 m on the
UTM grid and 2.0062 m by WGS84 geodesic. The checks share an east-block parcel
and a west intersection with fit observations. Three lie outside the fit
bounding rectangle.

## Neighboring sheet seams

```sh
cd ~/iowa-old-houses-lab
LEFT='g02629190102:02629_02_1901-0162:'
RIGHT='g02629190102:02629_02_1901-0171:'
PROJ_NETWORK=OFF ~/oih-env/bin/python -B scripts/pipeline.py seam "$LEFT" "$RIGHT"
PROJ_NETWORK=OFF ~/oih-env/bin/python -B scripts/pipeline.py seam "$LEFT" "$RIGHT" --json
PROJ_NETWORK=OFF ~/oih-env/bin/python -B scripts/pipeline.py seam "$LEFT" 'g02629190102:02629_02_1901-0172:' --summary
PROJ_NETWORK=OFF ~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_seams.py'
```

Pass two exact placement keys, including the trailing colon for an unsplit
placement. There is no implicit part matching. The command reads the saved
evidence index, runs the Node viewer integrity check, and reads only local
metadata and historical observations. The current state uses the checked
tracker anchors, original crop and mask, and approved-lock registry. With
`--summary`, the report omits per-feature records. Combine it with `--json`
for a compact machine-readable report. Missing and unsupported comparisons
remain in either format. An exact pair can have no supported measurements.

### Measurement and evidence contract

[lab_seams.py](../scripts/lab_seams.py) accepts exact placement keys, verified
crop regions, and x-right/y-down UV in each unrotated crop. A geometry state
supplies that same region and three viewer latitude/longitude anchors for
each key. Each endpoint is projected independently with the continuous
viewer interpolation in EPSG:3857, then converted to NAD83 / UTM zone 15N
(EPSG:26915). The signed vector is right minus left in command order, positive
east and north. A point uses the radial length. A normal-only tie explicitly
defines a line through its recorded neighbor pick and a second UV on that
neighbor. It uses the signed projection onto the left-hand normal of that
direction and reports the perpendicular vector and its absolute length.
Swapping command order reverses signs while preserving the line definition
and distance. Units are grid metres and international feet at 0.3048 m per foot.

[lab_seam_replay.py](../scripts/lab_seam_replay.py) adapts the reviewed first-run
`east-screen-01.json` and `east-screen-02.json` formats. Other indexed seam
records appear as unsupported until their coordinate and measurement
conventions have a verified adapter. The archived east line probe advances
10 pixels along the saved display axis at width 810, using the saved
quarter-turn and source dimensions to recover the unrotated UV probe. This
convention comes from the recovered `seamtest.py` text in the
[first-run archive](../data/history/2026-12-17/research-code.json).

Each saved trial changes only its originating placement in the measurement
and uses the recorded neighbor snapshot for every original and experimental
score. Current scores use both current placements. Archive distances are
compared after calculation within their 0.001 m display precision. Point
and cross-track summaries and worst regressions are separate. Originals
are paired with their own trial when computing regressions. The engine
preserves repeated provenance, flags exact duplicate and reciprocal
endpoint records, and retains distinct line definitions. Shared linework,
nearby picks and common registration can correlate any of these records.
Callers can reuse one normalized evidence index across multiple pair calls.

Visibility records distinguish a saved source pick, crop inclusion, and
static mask inclusion. The known Revised 1901 exceptions, unapplied trial
masks and PBX context stay attached to the relevant placement. A pick in
the 65a/65c part frame is not transferred into a different revised display
layer. Static geometric contact compares the current ordinary footprints
before PBX with straight grid-space chords. The report keeps that result
separate from historical index adjacency, saved network summaries,
archived footprint clusters and renderer evidence. Overlap and a small
relative residual leave legibility, rendered continuity and absolute
property alignment unresolved.

### Saved Vine Street replays

For 162 → 171 the original and current scores coincide. All nine archived
values reproduce to the displayed 0.001 m, with a maximum difference of
0.000487 m. Two of the three points are outside Sheet 162's ordinary static
mask. Both placements are deferred and unlocked.

| Feature | Original and current (m) | Saved translation (m) | Saved rigid (m) |
| --- | ---: | ---: | ---: |
| Vine hydrant NW of E 5th | 10.762 | 7.636 | 7.368 |
| E 5th / Vine mains | 6.332 | 3.203 | 2.936 |
| E 4th / Vine hydrant SE | 8.935 | 5.868 | 5.704 |
| RMSE | 8.865 | 5.859 | 5.640 |

For 162 and 172 the reports record two different normal-only Vine main
picks with opposite originating sheets. The north/south and east/west
components of their perpendicular offsets remain available in JSON.
Both picks on Sheet 162 are outside its ordinary mask. All seven archived
distances reproduce to 0.001 m, with a maximum difference of 0.000402 m.

| Originating trial | Original and current (m) | Translation (m) | Rigid (m) | Similarity (m) |
| --- | ---: | ---: | ---: | ---: |
| 162 trial against saved 172 | 9.449 | 12.226 | 12.507 | — |
| 172 trial against saved 162 | 9.032 | 0.614 | 0.585 | 3.107 |

The rigid trial on 162 worsens its check by 3.059 m. The rigid trial on
172 improves a different pick by 8.447 m. The current ordinary footprints
intersect for both pairs, while actual PBX trim and rendered continuity
remain unknown. The historical network entries refer back to the measured
pairs and contribute no additional observations.

## Candidate evaluation

```sh
cd ~/iowa-old-houses-lab
KEY='g02629190102:02629_02_1901-0162:'
PROJ_NETWORK=OFF ~/oih-env/bin/python -B scripts/pipeline.py evaluate "$KEY"
PROJ_NETWORK=OFF ~/oih-env/bin/python -B scripts/pipeline.py evaluate "$KEY" --json
PROJ_NETWORK=OFF ~/oih-env/bin/python -B scripts/pipeline.py evaluate 'g02629190102:02629_02_1901-0157:'
PROJ_NETWORK=OFF ~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_candidate.py'
```

The command checks the viewer and reads the evidence index for one exact
placement. It compares original frozen anchors, current checked anchors,
and saved experimental anchors. A different archived original is recorded
as a separate state. The supported archive adapters are the first-run eastern
screen reports already used for seam replay. Other formats and records with
ambiguous placement identity remain visible as evidence gaps. The engine
neither fits nor applies a transformation.

### Comparisons

- **Absolute geography.** The same normalized source pick is projected
  under each supplied state through the continuous viewer geometry to UTM
  zone 15N and compared with its independently projected saved lon/lat
  target. Fit, model selection and evaluation use separate statistics and
  are empty when no supported measurements exist for that role. The legacy
  holdout is shown as historical evaluation. The report compares separately
  against archived RMSE and point errors after calculating the new scores.
- **Relative seams.** The Phase 5D pair diagnostics recover every supported
  recorded seam for the selected placement, including picks originating
  on another sheet. Current neighbors stay fixed in all candidate
  comparisons. The distinct archive replay retains the neighbor snapshot
  and originating trial recorded at the time. Current ordinary geometric
  footprint contact, historical index leads, pooled contact clusters, and
  measured and rendered relationships stay separate. Pooled cluster
  membership does not establish a specific neighbor edge.
- **Support.** JSON reports named features, signed east/north bias,
  RMSE, median and maximum errors, feature regressions, and distances in
  metres and international feet. Point and normal-only errors have separate
  summaries. It also reports fit UV hulls, checks outside those hulls,
  changes by recorded parcel group, shared parcels and reference lineages,
  exact duplicate picks, and unknown extent of perimeter support. Duplicate
  pairs split across absolute roles are excluded rather than counted as
  independent validation. Relative reciprocal picks keep provenance and
  distinct line definitions. Pooled counts describe observations, not
  independent samples. Protected neighbors are fixed and retain their
  approval status. Unapproved neighbors supply approximate relative
  evidence. Static mask exclusions and display exceptions stay separate
  from unverified PBX, rendered visibility and preservation of structures.

[lab_candidate.py](../scripts/lab_candidate.py) scores supplied states and
labels diagnostic outcomes. [lab_candidate_replay.py](../scripts/lab_candidate_replay.py)
accepts a reader and a reusable index for future batch callers. The rules
use the direction of observed error changes with no acceptance threshold
or weighted score. A protected placement requires further review.
Without a comparable evaluation set the evidence is insufficient.
When absolute evaluation and seam changes conflict, the label is
`conflicting evidence`. With unchanged or worsened absolute evaluation and
no opposing measured gain, the label is `retain original`. Better absolute
evaluation with unresolved boundaries, reference bias, or local evaluation
regressions requires further review. A promising label requires those
concerns to be resolved. Historical replay leaves boundary support open
and cannot establish fresh independent validation. The labels never approve
or publish a placement.

### Demonstrated historical cases

| Placement and model | Fit RMSE before → after | Historical evaluation RMSE before → after | Diagnosis |
| --- | ---: | ---: | --- |
| 162 rigid | 3.545 → 1.684 m | 3.738 → 1.474 m | Conflicting evidence |
| 157 rigid | 1.467 → 0.899 m | 1.116 → 1.735 m | Retain original |

For **162**, original and current anchors coincide. The rigid state improves
all eight absolute checks. They lie outside the fit hull and share one
parcel fabric, so their agreement does not resolve historic continuity or
reference bias. With current neighbors fixed, the rigid state improves 12
and worsens seven of the 19 originating seam measurements, plus worsens one
incoming 172 tie. Across all 20 observations, point RMSE improves from
6.271 to 5.414 m while normal-only RMSE worsens from 5.766 to 6.873 m.
The largest originating rigid regression is 3.306 m at the E 6th / Walnut
SE hydrant toward 153. Twelve of the 20 ties have a static mask exclusion
on one or both placements. All 61 saved seam distances reproduce at
their archived millimetre rounding. No published shift is warranted by
this replay.

For **157**, both translation and rigid improve fitting error and worsen
historical evaluation. The index has no supported exact outward pair
measurement. The highest-value next evidence for 162 would be independent
feature identification at the Walnut joins toward 153 and the Vine
main toward 172, plus fresh controls spanning opposite sides of those
joins with independent registration and verified visibility. For 157,
prioritize a separately registered block-edge check on the Capitol/Walnut
side away from the Des Moines/Grand fit. A broader batch, new control
collection, viewer verification and changes to any placement remain
outside this diagnostic phase.

## Joint neighboring placements · Phase 5F

Run from the lab root. Both diagnostics verify the viewer and work offline.
Append `--json` to either command for the numerical record. See the
[eastern comparison and frozen inputs](runs/20261220T0245Z-east-5f/README.md).

```sh
cd ~/iowa-old-houses-lab
export PROJ_NETWORK=OFF
~/oih-env/bin/python -B scripts/pipeline.py joint \
  'g02629190102:02629_02_1901-0162:' \
  'g02629190102:02629_02_1901-0163:' \
  'g02629190102:02629_02_1901-0172:'
~/oih-env/bin/python -B scripts/pipeline.py joint-fit \
  --input docs/runs/20261220T0245Z-east-5f/synthetic.json \
  --sha256 59d0da43b7c8d6f7e3d1d9e3968c62d9bb98db5db61c5e5668d916d8f79e2fdf
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_joint.py'
```

### Reading the comparison

[Joint replay](../scripts/lab_joint.py) takes 2–6 distinct exact keys, up to
256 combinations and 20,000 seam scores. It uses the full evidence index,
including incoming observations. The first state is current, called original
when the two coincide. The product follows argument order with the last key
varying fastest. Identical anchor arrays occur once. Approved members have
only the current choice. External peers always use current checked geometry.

Look up a combination's absolute results in `placements[key].absolute` by
selected state. Phase 5E archive comparisons there retain their own original
basis. All joint changes compare with combination 0. Each pair occurs once.
For every combination, recover both endpoint positions and any normal from
the selected anchors. Use the first key in the pair as left for signed offsets.
Phase 5D groups exact reciprocal picks and keeps distinct line definitions.
The observation ID links each score to its occurrences and static mask tests
in `definitions`. A current static contact with no measurement appears in
`unsupported_contacts`. This screen uses ordinary masks and grid-space chords.
Neither it nor recorded adjacency identifies corresponding features.

Minimize each available historical evaluation point RMSE by placement and
each internal and outward point or normal-only RMSE separately. Empty groups
have no objective. Fit and selection remain separate diagnostics. A combination
dominates another if all these errors are no larger and at least one is smaller,
rounded to eight decimal places in metres to suppress numerical noise.
`multiple_gains` means two or more decreases versus unchanged even if other
objectives worsen. Read `objective_regressions`, `absolute_regressions`,
`seam_regressions` and the individual changes together. The console previews
up to twelve frontier cases and unchanged. No ordering implies acceptance.
Pooled RMSE counts measurement definitions, including correlated linework.
All east-screen observations are exploratory.

### Translation manifest and safeguards

[The solver](../scripts/lab_joint_fit.py) accepts a frozen v1 JSON file
(up to 256 KiB) and the independently recorded SHA-256 of its exact bytes.
Use the [synthetic example](runs/20261220T0245Z-east-5f/synthetic.json) as
the schema. Before any experiment freeze its ID, single translation hypothesis,
decision and exclusion rules, provenance, roles, correspondence rationale,
uncertainties and radial shift limit. Preserve revisions separately. The
example contains its entire generated source. Real manifests require
`synthetic: false`, exact live keys, regions, anchors, matching approvals and
a `source_sha256` per placement. Verify the actual source hashes, continuity,
independence and uncertainty budget separately. The CLI checks digest format
and live geometry without opening imagery. Synthetic keys use unused 9xxx IDs.

- Supply 2–12 placements and 1–96 observations. Approved and explicitly
  `fixed` placements have no parameters. For each record give a unique ID,
  exact key and unrotated crop UV. An absolute point has `target_m` in
  EPSG:26915 east/north and requires justified `independent: true` for fitting.
  A relative point has `peer` and `peer_uv`. Add `line_uv` on that peer
  to measure only the perpendicular component.
- Record feature, block, street, parcel, upstream family, exposure, basis and
  role. Assign fit, selection and evaluation before inspection. An excluded
  ID needs a reason. Keep each physical group and identical source pick in
  one role. A shared family across roles or prior exposure marks exploratory
  results. Only fit equations enter any solve, including deletion trials.
  Exact duplicates collapse with matching metadata. Choose one independent
  contrast per fit feature before freezing. The tool rejects additional
  contrasts instead of counting a shared point repeatedly.
- Specify `sigma_m` (1e−6 to 1e6 m) and document the uncertainty of the
  **difference** along one axis, isotropic for points. Account for both picks,
  registration and historical ambiguity. Exclude unbounded identities.
  Each squared residual receives weight 1/(sigma² × N), where N is the
  largest membership count of any declared dependency group for that row.
  Thus the sum of influence factors 1/N in each group is at most one.
  This conservative cap is a sensitivity assumption, without a calibrated
  covariance interpretation. It cannot resolve common geographic bias.

### Equations and diagnostics

Each free placement has two translations in the same NAD83 / UTM zone 15N
grid in metres. For source position p and absolute target or peer position q,
solve t(source) − t(peer) ≈ q − p with zero correction at absolute targets
or fixed peers. Project both sides onto the peer's initial grid unit normal
for a line. Weight rows by the square root of their weight and solve by
NumPy SVD. Rank tolerance is machine epsilon times the larger matrix dimension
times the largest singular value. Columns are interleaved east and north.
Null vectors show unresolved modes. Component drift counts the unrestrained
dimensions of a shared translation. Fixed peers are boundary conditions.
Disconnected components each need their own support.

Conservative diagnostic gates withhold the entire proposal for deficient
rank, fewer than two absolute blocks or distinct targets per free component,
condition number above 1e6, reciprocal smallest singular value exceeding
the shift limit, or a shift beyond the declared limit (at most 100 m).
These are engineering screens. Two blocks can still share a systematic
error. No clipping to the bound, pseudo-anchor or minimum-norm drift choice
is used. A fixed neighbor alone cannot authorize an absolute shift.

For supported systems the report deletes each fit record, block, street and
family, recomputes weights and rank, and halves or doubles the relative row
scale separately. A Huber sensitivity check downweights vector lengths above
1.5 declared sigmas for at most 20 iterations, stopping below 1e−8 m change.
This illustrative check never selects a model. Sensitivity shifts are grid
parameters. The primary least-squares proposal is converted through the
three viewer anchors, checked on an 11 × 11 UV grid including edges and
hashed before scoring. All roles are then measured through the encoded
viewer interpolation, including reprojected peer normals. Review every
absolute regression separately from relative changes. A successful command
can report deferral. No output changes the viewer or grants approval.

## Historical feature clipping

Run from the lab root.

```sh
~/oih-env/bin/python -B scripts/feature_clip.py --examples
~/oih-env/bin/python -B scripts/feature_clip.py --examples --json
~/oih-env/bin/python -B scripts/feature_clip.py --input /path/to/feature.json --json
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_feature_clip.py'
```

The input is one JSON object up to 64 KiB. Use the exact placement key with
part, its IIIF region and an explicit feature identity, provenance and
uncertainty. Geometry uses GeoJSON Point, simple LineString or Polygon
coordinates in the declared 2D unit frame. For example, the saved probe is:

```json
{
  "key": "g02629190101:02629_01_1901-0063:",
  "region": "full",
  "frame": "full-source-uv",
  "feature": "13th Street edge ink probe",
  "provenance": "docs/runs/20261218T0326Z-verification/README.md",
  "uncertainty": "Recorded point sample with unknown line extent",
  "geometry": {"type": "Point", "coordinates": [0.15, 0.018]}
}
```

Use `full-source-uv` for features crossing a crop boundary and `crop-uv`
for picks normalized to the unrotated crop. Positive x goes right and
positive y goes down. Percent crops use nominal edges. The report measures
each stage cumulatively against the supplied geometry. Area and line length
use normalized full-source coordinates. These lengths use the normalized axes
as the metric. Points give closed-boundary inclusion separately. Polygons and
lines require positive retained area or length to count as partially retained.

The command verifies the ordinary viewer masks via Node. It reads stored PBX
from the compatible Sheet 63 and 73 Safari records. An explicit recorded null
means no trimming. Missing PBX yields unknown wherever a feature still survives
the static mask. JSON includes every replay state and matched first-load
comparisons. A comparison flags changes in retained geometry, including shifts
with equal retained fractions. The Python `measure` entry point also accepts
a mapping of independently verified crop-UV PBX states with `retained` values
of null or `{x, y, w, h}`, or an absent field for an unknown rectangle.

The calculation applies to supplied geometry, with box fractions representing
the box only. Actual rasterization, antialiasing, viewport visibility, Revised
1901 mask exceptions and coverage by neighbors fall outside this calculation.
The [Phase 6A replay](runs/20261220T0609Z-feature-6a/README.md) records the
observations and limits for the two historical examples.

## Complementary historical clipping

The command evaluates proposed masks offline. The output can be stored
outside viewer data and contains the complete proposed crop-UV geometries.

```sh
cd ~/iowa-old-houses-lab
export PROJ_NETWORK=OFF
~/oih-env/bin/python -B scripts/complement_clip.py --replay 49-67
~/oih-env/bin/python -B scripts/complement_clip.py --replay 47-65
~/oih-env/bin/python -B scripts/complement_clip.py --replay 49-67 --json > /tmp/oih-6b-49-67.json
~/oih-env/bin/python -B scripts/complement_clip.py --replay 47-65 --json > /tmp/oih-6b-47-65.json
~/oih-env/bin/python -B scripts/complement_clip.py --input /path/to/proposal.json --json
~/oih-env/bin/python -B -m unittest discover -s tests -p 'test_complement.py'
```

The JSON input is up to 256 KiB. Supply these fields.

| Field | Contract |
| --- | --- |
| `placements` | Object keyed by exactly two repository placement keys including part. Each value has the exact IIIF `region` and `provenance` establishing the unrotated returned crop. The command checks current geometry with Node and reads current anchors and existing masks. |
| `route` | Object with `key`, `region`, `frame: "crop-uv"`, ordered `coordinates` and `provenance`. Endpoints can extend past the source to cross the shared area. |
| `ownership_seeds` | Array of claims with `owner`, `route_uv` in the route layer's frame, and `provenance` giving the historical rationale. Put a seed strictly inside each piece. For two pieces in a single connected overlap, one seed assigns one piece and the other follows by elimination. |
| `features` | Optional array of protected outlines or documented proxies. Each has `id`, `owner`, exact `key`, `region`, `frame: "crop-uv"`, `provenance`, `uncertainty` and GeoJSON `geometry`. Accepts points, lines, polygons, and multipart lines or polygons. Reusing a physical feature ID with different owners flags conflicting ownership. |
| `trims` | Optional `ordinary` and `fixed_trim` maps of placement key to `provenance` and `rectangle` in crop UV. Use `{x,y,w,h}` for a recorded PBX trim or explicit null for disabled trimming. Missing evidence yields unknown for the affected comparison. |

The viewer's continuous three-anchor affine maps each crop into EPSG:3857
before intersection. The engine assigns only shared polygons and keeps each
layer's exclusive area. It reports coverage against the pre-partition
footprint union. Overlap is the area covered by at least two layers.
Duplicate coverage counts additional layers over the first, so triple
coverage contributes twice. Both measure geometry. The area estimate scales
each Web polygon by the local EPSG:26915 area Jacobian. This retains tiny
overlap measurements that transforming vertex chords alone can distort.
The archive comparison also reports its original area convention.

A proposal includes each polygon component, including small detached pieces
and holes. Encoding as the viewer's single-ring mask is available only for
a valid single ring. Conflicting seeds, incomplete routes, unassigned pieces,
protected feature intersections and loss on the documented owner require
human inspection. A feature may survive numerically while losing legibility
on screen. The report preserves the input provenance and uncertainty,
scores retention by variant, and leaves same-feature replacement unknown.

The two historical replays use their saved placements and explicit mask
operations. Their allowances apply only in those replays. See
[Phase 6B findings](runs/20261220T0619Z-complement-6b/README.md).

## Rendered historical coverage

Run one case at a time from Terminal with Safari available on the workstation.

```sh
cd ~/iowa-old-houses-lab
export PROJ_NETWORK=OFF
~/oih-env/bin/python -B scripts/render_coverage.py 63-73 --inspect
~/oih-env/bin/python -B scripts/render_coverage.py 63-73
~/oih-env/bin/python -B scripts/render_coverage.py 49-67
~/oih-env/bin/python -B scripts/render_coverage.py 47-65
~/oih-env/bin/python -B scripts/render_coverage.py 47-65 --inset
node tests/renderer.cjs
```

Use `--inspect` on any case to verify its cached sources and geometry
without launching Safari. Each run prints a new temporary directory with
`results.json`, incremental `states.jsonl`, and up to two PNG contact sheets.
Set `RUN_DIR` to the printed path before reading the results.

```sh
RUN_DIR='/path/printed/by/the/case'
ls -lh "$RUN_DIR"
~/oih-env/bin/python -m json.tool "$RUN_DIR/results.json"
```

The server accepts only local connections on 127.0.0.1, serves an allowlist
under a random path, enforces local content loading, and closes when done.
The renderer is the SCV and PBX block from the verified lab viewer, with local
Leaflet matching the archived asset hashes. Each case uses six fresh iframe
sequences at 1280 × 800 with DPR 1 and 2, and 390 × 844 with emulated DPR 3
capped at 2. Zooms run low–high–low and high–low–high. The edge case uses
15/18 and the property-scale seams use 17/20 to increase the chance of
requesting different widths. The run stops on a missing local response, a
failed image, a 20-second frame timeout, or a 180-second case timeout.

63/73 uses the archived original anchors and ten exact cached LOC JPEGs.
49/67 and 47/65 use the saved experimental or display transforms and
derivatives of the verified cached full JP2s. The derivative is resized
with Lanczos and encoded as JPEG quality 92 with 4:4:4 sampling. The
historical University browser response series is incomplete. The results
name each derivative and its parent hash.

Ordinary mode measures the actual combined SCV buffer. Other variants
call the actual draw method with the same loaded images and anchors using
temporary clipping overrides. Isolated draws pass one layer at a time.
63/73 compares ordinary PBX, static masks without PBX and a fixed rectangle
per source. The fixed rectangles enclose every recorded PBX rectangle plus
the documented feature proxies. 49/67 keeps the working-image base rectangles
for the comparison and draws each archived complementary variant with PBX
disabled. The 47/65 display exception uses the linked full-source layers and
applies the saved masks with PBX disabled. Geometry, including mask variants,
is recorded separately from rendered observations.

Pixels are counted in bounded viewport windows. A gap is transparent in
the comparison and visible with PBX disabled in the reference. Reduced
opacity is reported separately. Overlap counts pixels covered by multiple
isolated layers. The dark or strongly colored pixel heuristic flags candidate
coincident ink. It can miss faded strokes, and color overlap leaves identity
unresolved. Paper-colored and unclassified losses have separate counts.
The May box is a proxy with on-screen pixel centers counted only inside its
projection. The point probes retain the rounded and continuous prediction
difference and the alpha sampled at the rounded prediction. These samples
leave independent ink-center offsets, legibility, and complete building
preservation unresolved.

Cross-start comparisons require identical final URLs, dimensions, viewport
window and rounded transforms. PNG panels show the corresponding composite
and isolated draws. The browser totals and manual observations apply only
to the recorded windows. [Phase 6C evidence](runs/20261220T0636Z-rendered-6c/README.md)
