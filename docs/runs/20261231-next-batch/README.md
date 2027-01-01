# Next batch · progress save · December 31, 2026

In progress. **Nothing here is on 1901 Revised yet.** Tyler's rules: [handoff](../../HANDOFF.md).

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

## Next

1. Choose display edges. Work on the full scan with `fullplane()` in `tools/rep.py` so old split crops cut nothing. Remove black scan borders. Cut at street centres. New sheets give way to approved ones unless an approved margin prints over houses.
2. Approved margins likely needing a trim, which returns them to pending: 27 over 29, 76 over 77, 172 and 173 over 171, 33 over 54b. Check 57b and 57c over 58, and 153 over 162.
3. Check lost buildings and lost black ink, then compare before and after.
4. Integrate with a new edge control file, both trackers and both viewers, and publish as pending. The pattern is in [the compass cleanup](../20261231-compass-cleanup/README.md).

## Running the tools

Make an empty work folder with an `img` folder, `out` folder and an `all.json` containing `{}`. From there run `python <repo>/docs/runs/20261231-next-batch/tools/seg.py 171 162`. `OIH_WORK` overrides the folder. The tools fetch Library of Congress scans and Iowa 2017 parcels. Do not commit either.
