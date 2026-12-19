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
