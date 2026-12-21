# Phase 8E · Sheets 216 and 217

Started December 20, 2026 local time (December 21 UTC). Verified research remote `27b9d40de39ff646d3cdae73bd980b31ffcfc0e0` and local `921a92a0fa41112aa94b0f36524481f518dd647b` have identical trees. Lab main is `ccd3e0a33d49274fb8d3922c38a1bdbd12c616a2`.

Measure only Sheets 216 and 217. Hold 215 and any other intersecting placement fixed for relative checks. Reuse the Phase 8D western overlap. Look for matching sides of E 29th, Logan, Dean and the Fairgrounds perimeter. Exclude altered boundaries from fitting. Compare original and translation only where stable, geographically separated controls support both fitting and validation. Keep all placements and approvals fixed in the viewer.

The [design](design.json) and controls were fixed before scoring, with control SHA-256 `c1fe242a0167fa8e198ed79dad9b6b05893dcc497ebb4807c12d027ff45dd518`. Both scan sides were visually checked. Two distinct E 29th openings supply fit groups. Dean and the sampled E 30th perimeter frontages are held out. The 215 frontage series was already exposed in Phase 8D. No distributed, historically supported absolute fit was established for 217, and its joins are exploratory.

## Decision

**Retain Sheet 216 at baseline. Defer Sheet 217 at baseline.** No candidate anchors, masks, approvals, or viewer changes resulted. Sheet 215 is an unchanged relative witness. Sheet 218 is fixed for the east seam only.

| Check | Original | With 216 translated |
| --- | ---: | ---: |
| E 29th Walnut and Logan fit, four parcel corners in two openings, RMSE | 0.96 m | 0.62 m |
| E 29th north Dean holdout, two parcel corners, RMSE | 0.43 m | 0.46 m |
| North Walnut frontage versus fixed 215, absolute cross-track gap | 2.42 m | 3.03 m |
| North Logan frontage versus fixed 215, absolute cross-track gap | 0.66 m | 0.05 m |
| North Dean frontage versus fixed 215, absolute cross-track gap | 3.15 m | 2.54 m |

The fitted movement is 0.41 m west and 0.61 m north, about 0.73 m (2.4 ft). The openings used alone suggest 0.03 m north at Walnut and 1.18 m north at Logan. The held northeast Dean corner worsens by 0.05 m (0.17 ft). On the west approach to E 30th, the three held frontage-normal checks change from 0.19 to 0.43 m at Walnut, 0.18 to 0.43 m at Logan and 0.80 to 0.19 m at Dean. The 215 joins also trade agreement between streets. The local held evidence and pick tolerance do not justify moving 216. The diagnostic anchor coordinates are recorded only for replay.

## Historical coverage and exclusions

The 1901 sheet calls E 29th Hartley and E 30th Eastern Avenue. The regular residential openings at E 29th and the west-side continuations toward E 30th are identifiable in the Iowa State 1930s imagery. The newer cadastral corners match the correct block quadrants. The fit uses the south sides of Walnut and Logan. The holdout uses north Dean at E 29th and three separate E 30th cross-street frontages. For those last three, I measured the clear straight property side away from the corner and avoided the parallel strip or cut vertices near the main road. The E 29th corners are rings of Iowa Parcels 2017 feature 1778248. This is one shared geographic reference even across otherwise separate street openings. The old aerial corroborates the physical corridor but was not used as a survey or parcel-corner position. [Iowa State historical aerial collections](https://ortho.gis.iastate.edu/)

East of E 30th, present cadastral lines enclose larger tracts where 1901 shows smaller blocks, sheds and exhibition structures. The Grandstand visible in later evidence dates after this sheet. Neither it, the racecourse outline, the parcels around later Fairgrounds lots nor the modified Dean corner near E 30th serves as an absolute control. No independently located, historically identified feature well inside 217 survived this screen. [Iowa PBS Grandstand history](https://www.iowapbs.org/shows/fair/map) · [National Register historic district](https://npgallery.nps.gov/AssetDetail/NRIS/87000014)

Both targets have 100% static 1957 union coverage and no 1891 mask overlap. Volume 2 page 186 (32934) covers 55.13% of 216, with 15.22/19.35 ft withheld median/max. Page 237 (32935) covers 7.74% of 216 and 94.45% of 217, with 17.97/86.87 ft. The registration scores measure internal consistency. The newer maps' imagery, feature correspondence and registration ancestry were unverified here. The page 237 tail warrants caution near the Fairgrounds edge.

## Relative joins and coverage

The batch lists three direct ordinary footprint joins for the two targets.

- **215–216.** I replayed the five same-side Walnut, Logan and Dean frontage continuations from Phase 8D with 215 held fixed. The original normal discrepancies span 0.66–3.15 m. The largest regression under 216's translation is 0.61 m at Walnut. The source identity of individual lots across the join remains unestablished.
- **216–217.** Nine same-quadrant E 30th returns are drawn on both originals. The 217 returns lie 4.72–5.42 m west of 216. Their north component grows from 1.17–1.73 m at Walnut to 8.53–9.19 m at Dean. Radial discrepancy spans 4.96–10.55 m. With the proposed 216 shift it would still be 4.44–9.82 m. The persistent shift and changing along-street discrepancy argue against resolving the entire join with a single offset. Five west-side returns on 217 fall outside its existing static mask. Four east-side returns are inside. Small west-margin structures, including the source dwelling mark by Lyon and the small building near Grand, also lie outside the ordinary mask. Geographic ties and missing ink are separate problems.
- **217–218.** The matching road pair along the south exhibit margin, identified as the Logan continuation from the 217 labels and its parallel frontages, has 27.0 and 30.4 m cross-track discrepancies against fixed 218. Identity is strongest at the two road edges as a pair, with along-line station unresolved. The Cattle Exhibit circle gives a separate shared drawing feature. The visible stall sequence runs through 8–11 on 217 and 1–7 on 218. Against the circle estimated from 218's longer drawn arc, the shorter 217 arc has signed radial discrepancies from −15.9 to +3.2 m. Two of seven 217 arc samples are outside the static mask. This disagreement is relative to another unexamined sheet. It could reflect the placements, drafting or both. It does not identify a geographic correction, and neither the stalls nor associated outbuildings should be treated as disposable overlap.

The checks establish which source marks and static masks were sampled. Runtime PBX, mobile and desktop coverage, and legibility in the live composite remain unverified.

## Replay and efficiency

[Controls and source digests](../../../data/controls/20261221T030117Z-sheets-216-217-8e.json), [design](design.json), [replay](replay.py), and [results](results.json). Run `PROJ_NETWORK=OFF ~/oih-env/bin/python -B docs/runs/20261221T030117Z-sheets-216-217-8e/replay.py`. Two replays produced byte-identical output. The 216 working derivative is byte-identical to Phase 8D's. I reused its five west seam picks, the 8D parcel slice and the overlapping cached aerial context. Added one bounded 2400 × 2430 1930s JPEG (390,201 bytes) and one bounded slice of 299 verified parcel features. A bounded modern imagery request timed out. The run used the cached western modern context and the historical aerial plus parcel extension, with no retry. Sheets 217 and 218 were extracted from the local original ZIP, and 216 was a cache hit. There were no browser sessions or dependency changes. Cache use at closeout was 0.22 GiB with 78.78 GiB free.

All 116 Python tests, Node viewer and renderer checks, archive and disk audit, dependency check and historical verifier (77 file digests) passed. The tracker records 40 retained originals, 103 deferred, 97 unexamined, 15 approved, 5 rejected and zero pending. Only status, evidence link and note changed for the two target rows. Local excerpts and complete acquisition metadata are temporary under `/tmp/oih-20261221T030117Z-sheets-216-217-8e`. Cached western data remain under the Phase 8D directory and lab cache. The scans are the Sanborn Map Company 1901 Des Moines volume 2, Library of Congress Geography and Map Division. [Original atlas](https://www.loc.gov/item/sanborn02629_004/)

**Discovery index.** The E 29th grid supports keeping 216, while the same-side E 30th offsets change toward Dean and the Fairgrounds road and exhibit ring disagree on the far edge. These relative discrepancies and the clipped edge features justify deferring 217 until independently located historical controls establish the absolute frame.
