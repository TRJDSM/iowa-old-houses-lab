# First-run recovery · December 17, 2026

**The 44 formerly local attempts are preserved on lab main.** The warning in the December 17 workstation guide describes the state before this recovery. Use the live [tracker](../../placement-tracker.json) and [approval lock](../../approved-anchors.json) for current work. The historical tracker copies here still have nine approvals. Never copy them over the active tracker.

## Where to begin

- Read the [assessment](../../../docs/first-run-assessment.md) and [original morning report](../../../docs/morning-2026-12-17.md). The [run log](../../../docs/run-2026-12-17.md) and morning report preserve their original wording, including references to local-only work and the pending review of 49. The subsequent [human approval](../../../docs/sheet49-review.md) prevails.
- Look up a full source key in the [register](register.json). The same key in [acquisitions](acquisitions.json) identifies the exact control file, source request, available checksums and dimensions. Reference metadata includes parcel queries, counts, coordinate systems, returned aerial extents and image sizes. Each register comparison path is relative to this directory. Contact sheets can contain several labeled entries. Filenames describe the range, which can have gaps.
- For the recovered east-side evidence see [East 01](../../controls/east-screen-01.json) with 18 entries, [East 02](../../controls/east-screen-02.json) with 25, and the [187 acquisition record](../../controls/source-187-01.json). Together these supply 9 measured cases with 121 observations and 61 relative checks, 34 visual or directional screens and one incomplete acquisition.
- The [45 recovered previews](previews/) are existing parcel comparisons from first-run diagnostic displays. Blue lines are subsequent parcel geometry. The 73 translation and 172, 176 and 183 similarity images are research trials. The [49 preview](../../controls/sheet49-translation-01.jpg) was already tracked. Display copies have no authority over normalized observations, approved anchors or the actual renderer. Only 159 and 187 lack imagery. Credit for Sanborn source maps goes to the Library of Congress, Geography and Map Division. Parcel comparisons use Iowa Parcels 2017.
- [Numeric diagnostics](diagnostics.json) retain selected rounded traces including failed associations and warnings. Some lines were cut short at the time. These are supporting evidence only. The adopted observations, discarded trials and individual residuals are in the original [reports](../../controls/).

## Checkpoint history

| Reference | Meaning |
|---|---|
| [81f78cd](https://github.com/TRJDSM/iowa-old-houses-lab/commit/81f78cd51140e26450ddf9af5ee2d4f0234d90e5) | Earlier published state with 105 attempts |
| [Interim tracker](tracker-interim.json) and [rolling morning report](morning-interim.md) | Two otherwise unreachable local Git blobs. The tracker had 124 attempts and the report had 105. These are distinct snapshots. Original relative links in the interim report assume its former location under docs. |
| [Closeout tracker](tracker-closeout.json) | Exact original local bytes at 149 attempts, before approval of 49 |
| [5af23ff](https://github.com/TRJDSM/iowa-old-houses-lab/commit/5af23ffbe66f0fb7295cbde5ebed9395d1d9836b) | Updated operating instructions, cache helper and ten approvals used as the merge base for preservation |
| [e48283e](https://github.com/TRJDSM/iowa-old-houses-lab/commit/e48283ea8ef1ad4574a4400adc44e328164f36e7) | Recovered original files and reconciled tracker. Exactly 44 previously unexamined keys changed status, report and note. Every other entry came from the updated remote. |

The selected clone had no additional registered worktrees or stashes. The earlier temporary research directory was missing. The [recovered code and evidence index](https://github.com/TRJDSM/iowa-old-houses-lab/commit/aaec1868757aef8ffef740ab3c0d67d79bed951b) supplement the original files. The surviving six changed or untracked project files were captured directly, including a separate original tracker. The two earlier Git snapshots supplement them. No control was reconstructed from narrative text.

## Verify on a clean machine

Use a full Git clone with history. A source ZIP or shallow checkout may lack the historical objects required for the checks. Python 3.9 or newer, Git and Node suffice for verification. No imagery, GIS packages or network calls are needed once cloned.

```sh
git clone https://github.com/TRJDSM/iowa-old-houses-lab.git
cd iowa-old-houses-lab
python3 scripts/verify-first-run.py
node scripts/check-1901.cjs
python3 scripts/lab-cache.py status
python3 scripts/lab-cache.py check
```

The first check validates [SHA-256 digests](sha256.json), the original reports, source index, preview paths, script syntax and the historical 44-entry merge. The Node check validates the current viewer and lock. A failed disk preflight means stop before caching or processing. It does not invalidate a successful archival check. The preservation Mac reported approximately 2.8 GiB free against an 8 GiB reserve. The reserve was left unchanged.

## Recover code for inspection

The [code archive](research-code.json) contains 42 Python files, 12 earlier variants and 63 supporting snippets recovered from project commands and observed edits. The absolute home path was generalized. All sources have individual digests and pass syntax checks. Seventeen recovered scripts also matched complete listings previously printed during the run after trimming surrounding whitespace. There were no surviving originals for a complete byte comparison. No recovered research code was executed during preservation.

To extract readable files, supply a new directory outside the checkout. The verifier refuses to overwrite an existing destination.

```sh
python3 scripts/verify-first-run.py --extract "$HOME/oih-first-run-inspection"
```

**Inspect before importing.** Some historical modules write the tracker, viewer, reports or files in the current directory on import. The earlier fetcher has an expired deadline and predates the cache safeguards. Use the current [cache helper](../../../scripts/lab-cache.py) and [workstation instructions](../../../docs/WORKSTATION.md). Keep these scripts isolated from the active checkout.

| Files under the extracted scripts directory | Reusable part |
|---|---|
| geo.py, points.py, fast.py | Projection, viewer crop orientation, spatial filtering, parcel lookup |
| test.py, blocks.py, grid.py, sim.py | Corner picking and model comparisons. Inspect point identity and role before reuse. |
| lines.py, seamtest.py, seams.py | Directional screening and relative evidence. Nearest lines can be one lot off. |
| render.py, preview.py | Historical local SCV/PBX comparison harness and compact preview layout |
| record.py, screenlog.py, candidate.py, morning.py, closeout.py | Historical file formats and decisions. Replace old approval and path assumptions before adapting. |

The first run used Python 3.9, Pillow, NumPy, pyproj, Shapely, certifi and Leaflet 1.9.4. A complete dependency lock, all raw pixels and all scratch intermediates did not survive. The archive contains no private study exports, raw aerials, full scan archives, credentials or conversation logs. The source index records requests and available metadata, including cache-only batches. It cannot prove that today's services return the same bytes. The additional highland batch has only partial metadata. The three original ZIPs and two study exports were reported in ChatGPT Library and were not independently verified during preservation. Validate those separately before a future run. See the [current policy](../../../docs/AUTONOMOUS-RUN.md) and [method](../../../docs/METHOD.md).
