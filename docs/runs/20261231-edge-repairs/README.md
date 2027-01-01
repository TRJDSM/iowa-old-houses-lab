# Edge repairs on 1901 Revised · December 31, 2026

Owner-authorized batch from research `9893a5d`. Nine deferred placements now appear on 1901 Revised with corrected display edges: 191, 192, 194, 208a, 208b, 213a, 228, 237a and 237b. All are **pending owner review, not approved**. No sheet moved. The Full Map, pins and all 89 approved placements and their edges are unchanged.

[Decisions, limits and prior status](decisions.json) · [display control](../../../data/controls/revised-edge-repairs-20261231.json) · [Sheet 187 measurement](measure-187.json)

| Sheet | Confidence | Zoom to | Look for |
|---|---|---|---|
| 192 | moderate-high | Filmore & E 9th, Filmore & E 12th | Whole dwellings along Filmore. Empty second outline from 200 near E 12th |
| 194 | moderate-high | Walker & E 14th | One copy of Walker. About 1 m doubling on a few dwellings next to 193 |
| 213a | moderate-high | E Walnut & E 17th | Whole dwellings beside 168, Brooks strip. Small empty triangle near 159 |
| 237a, 237b | moderate-high | Elm & 6th, Valley Junction | Christian Church whole, no white gap. The 239 compass still covers it |
| 228 | moderate | Indianola & Hillside | No scale bar or stamp over 229. Heavy border from 229p2 still crosses dwellings |
| 208a, 208b | moderate | Euclid & 2nd (Hamilton) | Whole dwellings, no white gap or dark strip. Doubled block number 6 |
| 191 | moderate | Small & E 9th | Full row north of Small. Empty outline and printed 191 from 182 cross it, about 6 m apart |

## Method

Display edges were widened or cut back against the current Revised neighbours, including 182, 183 and 186. Cropped parts 208, 213a and 237 are re-expressed on the full scan so their edge can pass the old crop. `scripts/check-1901.cjs` verifies in the viewer's Web Mercator plane that each re-expression matches the original within 1 mm. The shared cuts of 208 and 237 now follow an alley and streets instead of crossing buildings. The halves were not moved together; their small relative offsets remain.

Every remaining overlap listed above comes from an approved neighbour's own margin, which this batch was not allowed to change.

## Sheet 187 and other items

First measurement of 187: 1.68 m RMSE and 2.89 m maximum over twelve unfitted block corners, moderate-high. Measured only, still deferred and not shown. 65b contains only the sheet number, a compass and a few line ends; the owner decides whether it stays a reference panel. 237c stays off the map as a reference panel. 197a, 197b and 226 were not touched.

## Checks

Viewer integrity, renderer fixtures, 136 Python tests and the historical audit including 77 hashes passed. Both edited viewers were opened in Chrome from a local server with live Library of Congress images. All seven lab areas were viewed at zoom 18; the main map was viewed at Small and E 9th, and its edges, anchors and membership compared equal to the lab by script. No phone check. Raw images and screenshots stay outside Git.

## Rollback

For one sheet, remove its key from the `REVIEWED1901` list, `edgeRepairs`, the control file and `unchangedReview`, restore `status`, `report` and `note` from `priorStatus` and `priorReport`, and update the checker's count, the note and `reviewBlob`. Do the same on both sites. Keep confidence history.
