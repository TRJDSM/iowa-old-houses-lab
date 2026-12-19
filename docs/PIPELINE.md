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
