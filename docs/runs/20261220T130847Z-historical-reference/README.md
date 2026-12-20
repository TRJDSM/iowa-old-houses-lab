# Consolidated historical reference integration

Started from research checkpoint `1b6661614d9ca9126d07016b0647274e1fc2ed15`.
Lab main was `a4f76bd98143cbf67ae76fb27ae5207c5bd110da`. Main map was
`7e417dfc6ad58c2f22662e0d153e1b96d4c6ba9d`. The ordinary 1901 SHEETS
array was identical to the array at the archived crosswalk's viewer
`249983dbc45357a4c9a5175aca550816da912912`. This integration measures
coverage and catalog quality. It generated no new placement fits or imagery
observations.

## Snapshot reconciliation

| Edition | Regions | Controls | Masks | Affine / spline | Scored | Ordinary candidates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1891 | 68 | 318 | 65 | 65 / 3 | 52 | 109 |
| 1957 | 449 | 2,237 | 449 | 443 / 6 | 392 | 218 |

Both saved and regenerated ordinary lookups give 109 placements with both
editions, 109 with 1957 only, and 42 with neither measured mask overlap.
All 102 currently deferred placements have 1957 candidates. Positive
intersection and the per-region 1957 cutoff happen to yield the same
placement count here. They differ at the region level and for area
queries. All 260 placement footprints and 514 available masks were supported.
Three 1891 regions have no mask. The combined counts apply to ordinary
coverage. Full Map rollback and the Revised 1901 linked display are
separate measurements.

The 1957 crosswalk writer reran in a temporary directory using the archived
viewer and produced a byte-identical CSV of 984 data rows. Both score
scripts ran in temporary directories and reproduced all saved fields.
The only byte difference in the scores was the 1957 line endings. The
1891 regenerated ordinary union areas and candidate region shares agree with
the archived values within the recorded rounding tolerance. A replay of the
old lookup found differences confined to the last reported digit on 94b
union and 162's page 33 share. The current 1957 ordinary lookup differs
from the CSV beyond rounding on one intersection. Sheet 167 against
`1957:2:31576` goes from 72.97% to 72.97831% because the current static
footprint is clipped to the source rectangle. The left mask edge extends to
negative crop `u` in that placement. No ordinary candidate pairs were
gained or lost in either edition. The archive files remain byte-for-byte
preserved. [1891 snapshot](../../../data/1891/coverage-1901.json),
[1957 snapshot](../../../data/1957/crosswalk.csv)

## Exact-key demonstrations

These are ordinary static union shares. The region column gives the
largest individual 1957 intersection and its stable ID.

| 1901 sheet | 1891 union | 1957 union | Largest 1957 region | Individual share |
| --- | ---: | ---: | --- | ---: |
| 48 | 0.00% | 100.00% | 1a page 75a, `1957:1a:65999` | 49.48% |
| 49 | 0.00% | 100.00% | 1a page 78a, `1957:1a:66001` | 43.21% |
| 66 | 0.00% | 100.00% | 3 page 314 [2], `1957:3:29792` | 39.38% |
| 67 | 0.00% | 100.00% | 3 page 316, `1957:3:29794` | 45.07% |
| 156 | 53.20% | 99.27% | 2 page 158, `1957:2:30696` | 74.92% |
| 165 | 76.82% | 64.06% | 2 page 174, `1957:2:31575` | 58.49% |
| 166 | 13.87% | 97.47% | 2 page 174, `1957:2:31575` | 59.17% |
| 175 | 0.00% | 98.86% | 2 page 194, `1957:2:32964` | 61.45% |
| 176 | 0.00% | 98.58% | 2 page 197, `1957:2:32968` | 87.85% |

For example, longitude −93.600 and latitude 41.590 hit 1891 page 35
and 1957 volume 2 page 174. The bounded four-coordinate example in the
pipeline guide covers 61.44% and 74.05% by union of their respective
editions. The 1957 result includes sub-1% regions whose shares are retained
outside the historical candidate cutoff. See the original controls and
inventory for the existing placement investigations. [Pipeline guide](../../PIPELINE.md#offline-1891-and-1957-references)

## Quality and verification

The 1891 and 1957 catalogs have 13 and 51 three-control affines,
respectively. Nine and 58 regions reached at least 100 ft on an archived
withheld point. Three and 12 triggered the affine conditioning flag.
1957 volume 3 page 386 [2] remains a particularly unstable search lead
with a maximum of 8,331.99 ft. The source sessions lack independent
registration and the 1957 controls have no landmark notes. Both editions'
source exports preserve dates, contributors and URLs. None establishes
feature-level historical continuity or actual visibility.

The metadata-only lookup and existing batch ran on the Intel Mac with
the lab environment. In the validation run the full batch took about
7 seconds internally, produced a 2.81 MB collection report, and used
about 117 MiB peak resident memory in the timed command. All 116 Python
tests, Node renderer fixtures, viewer integrity, historical verification,
pipeline audit and dependency check passed. The integrity checks covered
260 placements, 184 original scans, 15 protected approvals and 77 historical
digests. Local mosaic recovery remains optional. No full resolution raster
was opened or downloaded.
