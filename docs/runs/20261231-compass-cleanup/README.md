# Compass and scale bar cleanup · December 31, 2026

Owner request, after the [seam cleanup](../20261231-seam-cleanup/README.md): fix the leftovers at 208 and Elm first, approve nothing yet. From research `69eacc5`. Revised still shows 99 placements: 79 approved and 20 **pending owner review**. No sheet moved. Full Map and pins unchanged.

[Decisions, old and new edges, prior status](decisions.json) · [display control](../../../data/controls/revised-edge-repairs-20261231c.json) · [saved approval records](../../../data/controls/reopened-approvals-20261231.json)

| Sheets | Confidence | Zoom to | Result |
|---|---|---|---|
| 206, 208a, 208b | 206 moderate-high; 208a, 208b moderate | 2nd to 1st, south of Euclid | 206's compass, scale bar, printed 208 and empty outline are gone. 208 draws the block |
| 210, 208a, 208b | 210 moderate; 208a, 208b moderate | Ovid & 2nd | 210's printed numbers and doubled outline are gone above Ovid |
| 239, 237b | moderate-high | Elm & 6th, Valley Junction | 239's star is replaced by 237b's own Elm, with its printed street name |

206 and 210 were approved before and are pending again.

## Checks

Lost building check: none. Lost ink check: only compass, scale bar, sheet numbers, title and empty outlines. That check caught an early version dropping 208's lot line along the west side of 2nd Ave north of Euclid; it was restored before publication. Viewer integrity, renderer fixtures, 136 Python tests and 77 historical hashes passed, and both viewers were asserted equal to the tested layers.

## Remaining flaws

A thin south pointer from the 239 star crosses lots 17 and 18. Only 239 draws that ground, so trimming it would leave a hole. Paper tones differ where 206, 208, 237b and 239 meet.

## Rollback

Same method as the seam cleanup, using this folder's `displayBefore` and `before` fields.
