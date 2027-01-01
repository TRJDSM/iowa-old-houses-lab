# Batch 3 corrections · January 1, 2027

Overnight run, step 1. Five pending sheets were moved because a new check showed they were wrong or weak. Nothing new was added. All are **pending owner review**. 136 visible: 100 approved, 36 pending.

[Decisions and saved old versions](decisions.json) · [display control](../../../data/controls/revised-edge-repairs-20270101c.json)

| Sheet | This run | Feet off, original map | Feet off now | Spots | Confidence | Change and known flaws |
|---|---|---|---|---|---|---|
| 11 | edge only | 62.4 | 1.9 | 26 | moderate-high | Edge recut to meet the moved 26a. One of 26 spots is 11 ft off. 11th St is labelled twice. |
| 26a | moved | 65.4 | 4.6 | 18 | moderate | Corrected position, at Sanborn's own scale, replacing a stretched one. A few spots are still 6 to 10 ft off. Two scale bars cross at Pleasant and 9th. |
| 35 | edge only | 3.7 | 3.7 | 23 | moderate-high | Removed its faint copy of a house on 22nd St that 45 draws whole.  |
| 45 | edge only | 1.2 | 1.2 | 11 | moderate-high | Now draws its last house on 22nd St once, instead of half hidden under 35. The sheet is about 30 ft short between University and its bottom edge, so the join with 35 is uneven. |
| 46 | moved | 2.7 | 1.6 | 11 | moderate-high | Corrected position, at Sanborn's own scale. Batch 2 had it 29 ft too far south. University now meets 60 across the street. Nothing is shown east or south of it yet. |
| 59b | moved | 4.9 | 2.6 | 7 | moderate | Moved about 5 ft to fit the block edges better. Only seven clear spots. 20th and 21st St are labelled twice. |
| 59c | edge only | 2.9 | 1.6 | 9 | moderate | Edge recut to meet the moved 59b. 20th St is labelled twice. |
| 61a | edge only | 5.7 | 1.5 | 17 | moderate-high | Edge recut to meet the moved 62. 19th St is labelled by 59 only. |
| 61b | edge only | 6.4 | 1.4 | 15 | moderate-high | Edge recut to meet the moved 62. One of fifteen spots is 9 ft off, near 16th St at the top. 16th St is labelled twice. |
| 62n | moved | 32.7 | 3.7 | 13 | moderate-high | Corrected position, at Sanborn's own scale. It was one street width (57 ft) too far east. 18th St now runs straight into 61. Gillett to Carpenter only. The south part of sheet 62, below Carpenter, stays hidden. |
| 73 | edge only | 32.1 | 0.8 | 20 | moderate-high | Removed the margin north of Washington that lay over 80.  |
| 74 | edge only | 3.1 | 3.1 | 36 | moderate-high | Removed the margin north of Washington, with its printed 80, that lay over 80.  |
| 80 | moved | 25.5 | 1.5 | 21 | moderate-high | Corrected position, at Sanborn's own scale. Batch 2 had it one street width (52 ft) too far north. Jefferson now runs straight into 81, and the alleys and streets meet 73 and 74. No clear check along Spring Creek. |

## What went wrong in batches 1 and 2

80 was 52 ft too far north, 62 was 57 ft too far east and 46 was 29 ft too far south. Each had matched printed block edges to the wrong side of a street. That gives a small error at every spot, so the spot count alone did not catch it.

Two new tools prevent it. `tools/sfit.py` searches 80 ft around the start and keeps rival positions. `tools/nbr.py` then tests whether the lines and houses a sheet shares with its neighbors land on them. 80 rose from 7.9 to 21.2 on that test, 62 from 5.6 to 17.1 and 46 from 8.0 to 13.8. Close views agree: Jefferson, 18th and University now run straight through. Use both tests for every placement.

## Weak sheets left alone

- 182: a fixed-scale fit averages 1.6 ft, but opens gaps at E 9th and E 10th and covers Pennsylvania. Kept.
- 48, 59a and 169: no fixed-scale position was better at the same spots and with the neighbors. Kept.
- 45: a 33 ft move matches 35 better but opens a gap at University. Kept, with the house on 22nd St now drawn once.

## Rollback

Restore `before`, `displayBefore` and the old control `20270101b`. See [batch 1](../20270101-batch-1/README.md#rollback).
