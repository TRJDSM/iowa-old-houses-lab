# Next batch · December 31, 2026

Thirteen new placements and seven trimmed neighbours are on 1901 Revised, all **pending owner review**. 112 visible: 92 approved, 20 pending. Full Map and pins are unchanged. Tyler's rules: [handoff](../../HANDOFF.md).

[Decisions, flaws, old and new edges, prior status](decisions.json) · [162](162.json) · [171](171.json) · [27](27.json) · [display control](../../../data/controls/revised-edge-repairs-20261231d.json) · [saved approvals](../../../data/controls/reopened-approvals-20261231.json)

- **New:** 29, 35, 39, 54b, 58a, 58b, 58c, 60w, 77, 162, 171, 197a, 197b. Only 162 and 171 moved.
- **Approved before, trimmed, pending again:** 27, 33, 57b, 57c, 76, 172, 173. None moved.

## Done

- Measured 110 unfinished placements against 2017 parcel lines. [Triage](triage.json): best shift east and north in metres for the whole sheet and each quarter, with score, score at the current position and nearest rival. Lower is better. Trust a shift only when the rival is clearly worse.
- Checked the strongest one modern block edge at a time. [Edge offsets](edge-measurements.txt): metres from parcel edge to printed line, then sheet position. `zone-held-out rmse` leaves out a ninth of the sheet at a time.
- [Trial positions](trial-positions.json) for 171 and 162. Use `171shift` and `162affine`.

| Sheet | Finding | Position |
|---|---|---|
| 58a, 58b, 58c, 60w | Median error 0.0 to 0.4 m. Only 58b also has clear east-west checks | Keep original |
| 39 | 11 of 11 edges within 2 m | Keep original |
| 35 | 22 of 23 within 2 m, held-out 1.26 m | Keep original |
| 29 | 18 of 20 within 2 m, held-out 1.32 m | Keep original |
| 77 | 23 of 32 within 2 m. East side about 3 m off | Keep original, recheck against 76 |
| 54b | 12 of 14 within 2 m | Keep original |
| 171 | Held-out 2.92 to 0.97 m | Move 3.25 m north, 0.83 m west |
| 162 | Held-out 2.46 to 0.59 m; 0.4 m when measured again | Small affine stretch |
| 197a, 197b | Median 0.25 and 0.62 m | Keep original. The old 75 m conflict with 203 is a real jog in E Washington that 203 also draws. The rail curve runs from 197b into 203 |

## Stuck or set aside

- 48: most edges fit, but 47 prints a wide margin over it and has its own pinned renderer exception. The 9th St side reads 6 m off.
- 41, 46, 161, 170a: mixed offsets. Possible later batch.
- Sheet 197 also holds an Iowa Children's Home inset at N.E. 9th St. No placement key covers it.

## Edges

Scan borders are removed. New sheets stop at street centres, and approved margins are trimmed only where they printed over a new sheet. 57, 58, 59 and 60 were split because Sanborn drew the numbered streets too narrow. Each part keeps its own position, so a street label can appear twice. Cuts are in `tools/cut.py`, and final shapes in `decisions.json`.

## Checks

- Recorded joins not used in the fits: 162 to 171 fell from 8.87 to 3.41 m RMSE, 162 to 172 from about 9.2 to 1.20 m, and 162 to 161 from 2.85 to 1.74 m. 162 to unfinished 163 worsened from 4.08 to 4.94 m.
- `tools/chk.py` compares every removed strip with the result. It caught a barn on 57b and a shed on 171 that early cuts had removed. Both were restored. The one remaining building flag is two houses that belong to unfinished 60e.
- Lost ink is scan borders, sheet numbers, scale bars, compasses, empty outlines and duplicate street lines.
- Viewer integrity, renderer fixtures, 136 Python tests and 77 historical hashes pass. One seam test pinned the old 162 to 171 gap and was updated from 10.76 to 3.50 m. Its archived original value is still checked.
- Both viewers match the tested layers and were opened in Chrome.

## Next

60e, 57a and 59 would complete the area around 58. 161, 163, 153 and 169 border 162 and 171. 48 needs a decision about 47's wide margin.

## Rollback

For the seven approved sheets, restore `displayBefore` and the `before` fields from `decisions.json`, and move each record from the saved approvals back to the lock. For new sheets, restore `before` and remove the key from `REVIEWED1901` and `edgeRepairs`. Update the checker, note and `reviewBlob` on both sites. Keep confidence history.

## Running the tools

Make an empty work folder with an `img` folder, `out` folder and an `all.json` containing `{}`. From there run `python <repo>/docs/runs/20261231-next-batch/tools/seg.py 171 162`. `OIH_WORK` overrides the folder. The tools fetch Library of Congress scans and Iowa 2017 parcels. Do not commit either.
