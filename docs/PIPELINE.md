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
