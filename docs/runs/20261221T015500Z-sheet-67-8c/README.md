# Phase 8C · Sheet 67

Started 2026-12-20 local time (2026-12-21 UTC) from remote checkpoint `a9cd1981c0c34fbcf5107da6cd11b7b4e78cedec`, reconciled locally at `3eafe0c941dd1cbad5c4064da5d94480e63c0bd0` with the same tree.

Scope: one University-area Sheet 67 investigation. Check the 1957 references and the archived building, alley and frontage evidence against the current placements. Keep Sheet 49 and approved parts of Sheet 65 fixed. Read only local archives and bounded reference evidence. Treat previously examined geographies as exploratory. Fit only if independent historical controls and an untouched holdout can be established. Stop after the Sheet 67 decision.

## Decision

Keep `g02629190101:02629_01_1901-0067:` deferred at its baseline anchors. The withdrawn axis trial improves two relative joins, but still leaves a mismatch about as wide as the printed 16-foot alley at protected Sheet 49. Its earlier parcel checks share a registration family, and the 5th/Indiana check worsened from 1.65 to 5.71 ft. No fresh independent absolute control or untouched final group was established. No fit, mask edit, candidate submission or approval resulted.

## Eight returns on 8th Street

Both original scans draw both edges of 8th Street at Indiana and North, including matching street openings, pipe dashes and hydrant symbols. I picked the visible breaks on both edges at each opening, using the frontage stroke and its short return. The archived cross-sheet pairs had used 66's west frontage and 67's east frontage. Those sides bound the same street. Within a single current placement the distance across the four openings sampled is 48.9–50.3 ft on 66 and 49.3 ft on 67. The across-sheet east component rises from 41.3–41.8 ft to 50.9–53.3 ft under the trial, consistent with the same-side check improving. Treat the two intersections as two related geographic groups, with all eight observations exploratory.

| Same-feature comparison | Picks | Current median, RMSE, range (ft) | Withdrawn 67 median, RMSE, range (ft) |
| --- | ---: | --- | --- |
| Indiana at 8th, 67 minus fixed 66 | 4 | 11.7, 11.7, 11.1–12.3 | 2.4, 2.3, 1.8–2.7 |
| North at 8th, 67 minus fixed 66 | 4 | 21.5, 21.8, 20.9–23.1 | 5.1, 5.0, 4.3–5.4 |
| University duplicates, fixed 49 minus 67 | 7 | 42.7, 42.8, 41.5–44.0 | 16.7, 16.7, 15.9–17.4 |

At Indiana the current 67 returns lie west and north of 66 by 7.6–8.0 ft and 7.9–9.6 ft. At North their west offsets are 7.6–8.7 ft and north offsets 19.0–21.8 ft. The withdrawn geometry puts them 1.5–4.7 ft east and 0.8–3.9 ft south. The new picks have a working allowance of ±2 pixels per coordinate on each 2400-wide derivative. That allowance concerns ink picking only. The auxiliary frontage stubs, common source drawing and both sheets' georeferencing still limit the accuracy inference.

## University and the onward join

Checked the 1161 brick portion, small detached shed, opposite dwelling and both sides of the 16-foot alley against the original 49 and 67 JP2s. Shape, order and alley topology support the duplicated features. Sheet 49 adds the shed label. On the withdrawn 67 trial the repeated 49 features remain 15.1–16.8 ft east and 3.0–7.0 ft north. The seven points model one shared overlap, with coordinates preserved from the earlier investigation. All measured points on 49, 66 and 67 are inside their full source crop and current ordinary static masks. Live PBX and rendered visibility for current geometry remain unknown.

The approved Sheet 65 geometries are an onward check through 66. The nearest ordinary locked 65 part is 65a, 263 m from 67, and its Revised drawing is 269 m away. Both 65a footprints intersect ordinary 66 in the static calculation. The 65 source edge shows historical 11th Street. No direct 65/67 repeated-feature pair is supported. This footprint check leaves the 65/66 building and utility seam unmeasured. See the [archived split and mask review](../20261219T0244Z-university/SEAMS.md).

The existing local Safari 18.6 replay uses the archived temporary 49 similarity geometry and withdrawn 67 axis transform. It hit the 180-second limit after 11 of 18 states. Both completed desktop DPR 2 starts at zoom 20 agreed in the sampled window. The exact split had no transparent gaps and 720 reduced-opacity pixels out of 288,000, with minimum alpha 216/255. The saved allowance restored full opacity and raised isolated overlap from 720 to 2,160 pixels. I inspected the replay contact sheet. The shed, nearby small yellow structure and alley label remain legible in the allowance panel. Those pixels describe the archived two-sheet variant only. The incomplete sequence and protected 49's current geometry preclude a claim of live continuity. Full run JSON and imagery are temporary local files in the Safari replay directory, ending in `oih-6c-49-67-4gomyv89`. Its JSON SHA-256 is `0d7ec081f6ff2078937f39aa2583a2caf7bab354b12245a220cc83ef344b304f`. See also [the prior complete archived variant replay](../20261220T0636Z-rendered-6c/README.md#4967).

## Historical references

The offline lookup gives 0% static 1891 coverage and 100% 1957 union coverage of current 67. The union of regions meeting the 1% cutoff is 99.68%. Volume 3 page 314 [2] (29792) covers 19.63% of 67 and contains the current east Indiana and North witnesses at 8th. Page 316 (29794) covers 45.07% and contains the two tested 5th Street witnesses. Neither page's mask contains the tested University shed or alley lip. Those two points fall in volume 1a page 77a (66000). The adapted metadata gives withheld median/max of 6.83/12.06 ft, 11.06/13.80 ft and 23.03/25.61 ft, respectively. The regions supply search areas. Their registration ancestry and exact 1901–1957 feature continuity remain unverified. No matching 1957 raster was found in the local reference and cache locations checked.

The bounded 1950 Iowa State aerial already held in cache decoded at 3000 × 1268 with the archived hash and returned Web Mercator extent in [sources.json](../20261219T0244Z-university/sources.json). I inspected the projected 67 crop. Streets and roofs are visible, but the historical property sides and the University shed's identity could not be established in that crop. It was previously used in the University research and supplied no final control here. Source crops and full exploratory reference and complement reports remain temporary local files under `/tmp/oih-20261221T015500Z-sheet-67-8c`. The 1901 scans are Sanborn Map Company, Des Moines, volume 1, Library of Congress Geography and Map Division, Sanborn Maps Collection.

## Reproduction and verification

[Freeze](freeze.json) SHA-256 `1081c60c0ae3263b24e7d67306a5d3d9238d94c96ca4e9c7ecdd5b07a87232ec`. [Machine-readable results](results.json) include signed east and north differences, radial distances, exact inputs and frame conventions. The offline [replay](replay.py) uses existing repository geometry and reference code. Run `PROJ_NETWORK=OFF ~/oih-env/bin/python -B docs/runs/20261221T015500Z-sheet-67-8c/replay.py` on the starting geometry. Two runs produced byte-identical results. Python regressions (116), Node renderer and viewer, historical integrity (77 preserved hashes), pipeline audit and dependency checks passed. The index asset decoded as 4200 × 3897 WebP and its selector, recentering, opacity and deselection passed a Node smoke test with map stubs. Live index rendering was outside that smoke test.

**Discovery index.** Comparing opposite 8th Street frontages made a better-fitting trial appear to worsen the seam. Comparing both drawn sides to their same-side counterparts resolves that discrepancy at Indiana and North, while the University alley and the missing independent reference still block a release.
