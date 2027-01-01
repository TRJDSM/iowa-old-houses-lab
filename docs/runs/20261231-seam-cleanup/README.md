# Seam cleanup on 1901 Revised · December 31, 2026

Owner-authorized follow-up to the [edge repair batch](../20261231-edge-repairs/README.md), from research `aa6015f`. 1901 Revised now shows 99 placements: 81 approved and 18 **pending owner review**. Full Map geometry and pins are unchanged.

[Decisions, old and new edges, prior status](decisions.json) · [228 position fit](228.json) · [display control](../../../data/controls/revised-edge-repairs-20261231b.json) · [saved approval records](../../../data/controls/reopened-approvals-20261231.json)

| Sheets | Confidence | Zoom to | Result |
|---|---|---|---|
| 191, 182 | 191 moderate; 182 moderate-low | Small & E 9th | 182's empty outline and printed 191 removed |
| 194, 193 | 194 moderate-high; 193 moderate | Buchanan & E 14th | Each dwelling drawn once |
| 228, 229p1, 229p2 | 228, 229p1, 229p2 moderate | Hillside & Indianola | 228 moved. Border and second Adams removed |
| 192, 200, 193 | 192, 200 moderate-high; 193 moderate | Filmore & E 12th | Second outline, scale bar and printed 193 removed |
| 237a, 237b, 239 | 237a, 237b, 239 moderate-high | Elm & 6th | Compass arrow off the Christian Church |
| 208a, 208b | 208a, 208b moderate | 2nd Ave south of Euclid | One block number 6 |
| 187, 186, 188 | 187 moderate-high; 186, 188 moderate | Lyon, E 16th to E 17th | 187 shown for the first time |
| 213a | 213a moderate-high | E Walnut & E 17th | Not changed |

## Evidence

- **228 moved.** Its error grew from about 1 m in the north to 8 to 14 m at Hillside. An affine refit lowers block corner error from 5.00 to 1.04 m RMSE, and from 5.00 to 1.63 m with each block left out. Adams and Hillside against 229p1, not used in the fit, improve from about 14 to 3.5 m. It was pending, never approved.
- **No approved sheet moved.** Offsets for 191, 182, 192, 193 and 200 were small (2 to 3 m) and inconsistent.
- **213a triangle stays.** The 38.6 m² gap is past the paper edge on 159, 168, 213a and 158. It is blank street and no sheet can fill it.
- **187:** 1.68 m RMSE, 2.89 m maximum over twelve unfitted corners. Joins differ about 2 m at 186 and 3 m at 188.

## Checks

Viewer integrity, renderer fixtures, 136 Python tests and 77 historical hashes passed. Every trimmed area was compared for lost coloured buildings (none; the check was proved by hiding 194, which it caught) and lost black ink. The ink check found that an early 208 trim had removed the only "2ND OR" and that 239 had lost most of "Valley Junction". Both labels were restored before publication. What remains trimmed is sheet numbers, scale bars, borders, empty outlines and labels with another copy in view.

An early integration also gave 229p1 and 229p2 the wrong image region. Chrome showed it, and the integration now asserts that both viewers equal the tested layers.

## Remaining flaws

Compass and scale bar from 206 over 208 block 6, the 239 compass star in Elm, printing from 210 at Ovid, and a Small St width mismatch of about 4 m between 182 and 191.

## Rollback

`decisions.json` holds `displayBefore`, `anchorBefore` and the full previous tracker fields for each sheet. To put an approved sheet back, restore `displayBefore` and the `before` fields, move its record from the reopened approvals file to `data/approved-anchors.json`, and update the checker, note and `reviewBlob` on both sites. Keep confidence history.
