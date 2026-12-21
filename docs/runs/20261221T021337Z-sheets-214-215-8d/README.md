# Phase 8D · Sheets 214 and 215

Started December 20, 2026 local time (December 21 UTC). Verified research remote `7802840a14b2a9b636160fb3755a649285a62c0f`, local `53a7509fff1a6477588dedd1db0c92976911afe6` with matching tree and intact local ancestry, lab main `ccd3e0a33d49274fb8d3922c38a1bdbd12c616a2`.

The offline batch identifies two adjoining, unexamined unsplit placements on a regular east-side grid. Sheet 216 is the fixed outward comparison. The archived 1957 region 32932 overlaps both target footprints, with a 9.67 ft withheld median. Region 32933 covers more than half of 215 and has a 4.12 ft withheld median. These scores rank search leads. They do not supply absolute controls. No approved placement directly adjoins this cluster in the batch contact report. Preserve the viewer and all locks. Compare baseline with a per-sheet translation only if physically identified fit and check groups can be frozen. Stop after this cluster.

The source and observation manifest was frozen before scoring. SHA-256 `8ed9021e1c4b0a2abcdaf713ef15f2e40c36d58ac30585dd4f81e47b3c3930e7`. Ground controls, perimeter checks and seam probes were chosen by visible topology and source marking before measuring errors. At the 215/216 overlap, the initial apparent 29th Street return on 215 proved to be a single lot division; the frozen east comparison therefore uses corresponding same-side street frontages and omits the along-line component.

## Decision and measurements

**Retain both original placements.** The measured evidence supports keeping the original grid on these blocks. Neither trial warrants candidate status. Sheet 216 was held fixed and used only as the outward seam witness.

| Sheet | Held parcel checks | Original RMSE | Translation RMSE | Largest local regression |
| --- | ---: | ---: | ---: | --- |
| 214 | 7 corners, 4 groups | 2.89 m (9.49 ft) | 2.74 m (9.00 ft) | 1.34 m (4.40 ft), north side of Dean at E 26th |
| 215 | 7 corners, 4 groups | 2.52 m (8.28 ft) | 2.66 m (8.74 ft) | 0.72 m (2.36 ft), northeast corner of Dean at E 27th |

Each fit uses four point pairs from two separate openings. Each opening has equal weight. On 214 the attempted translation is −0.13 m east and +1.34 m north, with single-opening north shifts of +0.29 and +2.40 m. On 215 it is +0.73 m east and +0.85 m north, with single-opening north shifts of −0.11 and +1.81 m. The variation by opening and the direction reversal near Dean argue against a uniform move. On 214 the north Dean corner at E 26th worsens from 2.58 to 3.92 m, despite the overall 0.15 m gain. On 215 both E 28th north Dean corners and the E 27th northeast corner worsen. The trial anchors are recorded for replay. No candidate, mask edit or approval resulted.

## Historical identity and control limits

I compared the drawn E Walnut, E Logan and Dean corridors and right-of-way returns at E 26th (Elliott), E 27th (Noble) and E 28th (Osborn) with a bounded Iowa State GIS aerial pair and Iowa Parcels 2017. The dated aerials show the regular street and alley pattern north of Dean. The current parcel vertices follow the corner's printed frontage and actual block quadrant. Nearby strip vertices, curb bends, repetitive interior parcels and the redeveloped tracts south of Dean were excluded. Neither aerial was used as a parcel-boundary measurement, and no surviving foundation was certified.

The 1930s and 2023–25 travel-path crossings at four northern and central intersections differ by 1.72–3.58 m. These approximate center proxies include picking, registration and roadway effects. They corroborate the pattern, and their differences are bigger than either median trial displacement. The modern parcels provide one geographic lineage for all corners, including the holdouts. Street and block groups are spatially distinct, and the absolute reference bias remains unbounded at property scale. The historical series is the Iowa State 1936–41 statewide collection, with local flight date unavailable. The two bounded JPEGs total 1.01 MB and their returned 2400 × 1503 extents, CRS and digests were checked. The 2017 parcel slice has 272 verified features, with no truncated pages. [Iowa State GIS historical imagery](https://ortho.gis.iastate.edu/)

The offline historical adapter reports no 1891 coverage and 100% static 1957 union coverage for both study sheets. Volume 2 page 184 (32932) covers 50.23% of 214 and 24.58% of 215. Page 185 (32933) covers 54.69% of 215 and 19.34% of 216. The 1957 region records were used to shortlist the cluster. Their rasters and registration independence were unverified.

## Joins and small features

- **214–215 at E 27th.** The two originals depict opposite sides of E 27th, with reciprocal sheet references and matching E Walnut, E Logan and Dean lines. The current along-line span is 17.10–18.06 m. The relevant continuation discrepancy is perpendicular to the same north or south cross-street frontage. It is 2.27–3.06 m at baseline and 1.77–2.57 m with the translations. Along-street agreement alone cannot support moving either sheet.
- **215–216 east overlap.** The apparent vertical return in 215 is a repeating lot division, while 216 draws the actual E 29th (Hartley) intersection. Comparing identical sides of the continuous E Walnut, E Logan and Dean frontages, instead of pairing these different vertical lines, shows 2.42 m at north Walnut to 1.58 m after translation, 0.66 m at north Logan to 1.50 m, and 3.15 m at north Dean to 4.00 m. The east 215 same-side parcel-line checks independently reproduce the Logan/Dean regression within the parcel lineage. The along-line component remains unresolved, as does the precise overlap assignment for individual lots.
- The offline batch identifies no further direct ordinary contact outside the cluster. No approved neighbor is close enough to provide a direct tie. Both target scans have full crops with no ordinary static masks. The printed dwellings, sheds and alley lines were used to assess correspondence, and the measured seam endpoints are inside the static crop. PBX, browser appearance and complete small-feature coverage were outside this bounded investigation.

## Reproduction and closeout

[Controls and source metadata](../../../data/controls/20261221T021337Z-sheets-214-215-8d.json), [frozen design](design.json), [replay](replay.py), and [machine-readable results](results.json). The source derivatives decode at 2200 × 2590. The saved controls correct the thumbnail declaration to the Pillow default bicubic and the ink refinement to a local darkest-line profile. The picks, groups, extents and digests match the pre-score manifest. The corrected control SHA-256 is `a7a23f60fb846c0cde8264435842cf3930839267c5354c0e053f39aa78897c72`. Reproduce the numeric result with `PROJ_NETWORK=OFF ~/oih-env/bin/python -B docs/runs/20261221T021337Z-sheets-214-215-8d/replay.py`. Two replays were byte-identical. Original scans are from Sanborn Map Company, Des Moines 1901 volume 2, Library of Congress Geography and Map Division. [Original atlas](https://www.loc.gov/item/sanborn02629_004/)

All 116 Python tests, Node viewer and renderer checks, the historical verifier (77 hashes), dependency check and offline pipeline audit passed. The tracker records 39 retained originals, 99 unexamined, 15 approved, 102 deferred, 5 rejected and zero pending. Only the two target status/report/note records changed. The viewer, baseline, anchors and approval registry were preserved. Disk headroom was 78.81 GiB with 0.21 GiB of cache. Source extracts, full parcels, photo crops and the pre-score manifest remain in local cache and temporary files under `/tmp/oih-20261221T021337Z-sheets-214-215-8d`.

**Discovery index.** Point pairing at east 215 would have matched a lot division to a street return. Normal-only checks of repeated frontage lines reveal that the trial's Walnut gain comes with Logan and Dean regressions. Both original placements remain the supported disposition within the sampled grid.
