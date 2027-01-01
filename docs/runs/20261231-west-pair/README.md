# E 9th Street paired trial, Sheets 182 and 183

Research input `c439fd0313886b9cbb4d858ed0145f82d55f19e7`. Both placements remain deferred at original coordinates. No viewer or approval change. [Source fingerprints, picks, models, anchors, draft masks and rollback geometry](pair.json).

Tyler's local packet supplied two 2400 × 2827 full-sheet JPEG previews. Both matched the packet manifest. No aerials were in the ZIP. The cause is unknown. Keep all imagery private. Use the photographed street and alley returns on the same side of the right of way. The printed outlines can come from shared drafting, so a close match establishes relative continuity only.

| Placement | Current original | Trial confidence | Reason |
| --- | --- | --- | --- |
| 182 | Moderate-low | Moderate-low | A new similarity from scan pixels greatly improves the join. The western side around Pennsylvania still lacks a verified independent check. |
| 183 | Moderate-low | Moderate | [Saved affine trial](../20261231-offline-trials/183.json) reduces 11 parcel check RMSE from 7.13 to 0.87 m. All come from the same cadastral source. Small Street and the hydrant remain open. |

## Paired measurement

The five fit corners are Small SW, Maple NW and SW on E 9th and Lyon SW and Des Moines NE on E 10th. Seven other corners were held apart from fitting. These checks include previously examined outline returns and were used to compare models. They are exploratory. Hydrants were evaluated separately.

| Configuration | Seven corner RMSE | Four E 9th outline RMSE |
| --- | ---: | ---: |
| Both original | 6.13 m | 4.92 m |
| 183 affine, 182 original | 15.87 m | 15.29 m |
| 183 affine, translate 182 | 3.99 m | 3.05 m |
| 183 affine, rigid 182 from original grid | 2.44 m | 2.34 m |
| 183 affine, similarity from original grid | 2.04 m | 2.14 m |
| 183 affine, similarity from scan pixels | **0.67 m** | **0.67 m** |

The original 182 anchor axes meet at about 93.7 degrees in grid space. Starting from the scan allows a perpendicular model. The worst of seven held corners is 1.05 m in the last trial. Dropping one fit corner at a time gives 0.66 to 0.81 m over the same seven checks. The west side is extrapolated and anchor changes reach 1.84 m in this test. The source-to-trial movement of the upper right anchor is about 29 m, which needs independent corroboration.

## Limits and next evidence

The [191 outside-mask Small/E 9th northwest parcel lead](../20261222T062644Z-east-residential/observations.json) is 8.74 m from the 182 trial and 8.50 m from the 183 trial. Both plot north of it. The lead is outside 191's mask and was excluded from its headline metrics. Do not assume that it fixes a historical property corner. The [1957 contributor controls](../../../data/1957/controls.geojson) on pages 208 and 209 have unlabeled targets. Their positions informed inspection only. Do not convert proximity into a verified correspondence.

Tentative hydrant separations are 2.29 m at Maple, 15.74 m at Lyon and 3.80 m at Des Moines. At Lyon the projected 182 symbol lies off the left edge of scan 183. The 183 symbol may be a displaced reference or a different hydrant. Do not snap them together. The private static composite keeps the 182 symbol and excludes the 183 margin symbol. Confirm this treatment before any release.

The paired masks route the seam along E 9th, across Lyon and down E 10th. The static composite restores the dwelling and shed ink between Maple and Lyon, keeps the church at E 10th and removes duplicated blank block outlines. Original archive imagery, browser rounding, outward joins and full small-feature coverage were not verified in the live renderer. Recheck the western edge against 181 and 190 and the south and north neighbors before publication.

Next seek georeferenced pre-freeway references at Pennsylvania and Small, E 9th and Small, and both sides of Lyon. Check the true historical corners and residual direction before any further fit. Do not repeatedly score the same pairs. Rollback is to discard the trial. The live anchors have never changed.
