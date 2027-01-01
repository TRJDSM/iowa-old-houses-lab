# Batch 2 · January 1, 2027

Twelve new sheets are on 1901 Revised: 6, 7, 8, 45, 46, 61a, 61b, 62n, 80, 166, 181 and 184. Sheet 11, approved earlier, was corrected. Sheets 9, 12, 26a, 154 and 182 had edges changed only. All are **pending owner review**. 136 visible: 103 approved, 33 pending, counting batch 1. Full Map and pins are unchanged. Tyler's rules: [handoff](../../HANDOFF.md).

[Decisions, old and new edges, prior status](decisions.json) · [new positions](positions.json) · [display control](../../../data/controls/revised-edge-repairs-20270101b.json) · [saved approvals](../../../data/controls/reopened-approvals-20261231.json)

A spot is one clear modern block edge (2017 parcels) compared with the printed line on ground the sheet shows. Feet off is the average over the same spots at the original and new positions. Method: [batch 1](../20270101-batch-1/README.md).

| Sheet | Position | Feet off, original map | Feet off now | Spots | Confidence | Change and known flaws |
|---|---|---|---|---|---|---|
| 6 | moved about 43 ft | 18.7 | 1.7 | 28 | moderate-high | Corrected position, at Sanborn's own scale. The old one squeezed the sheet. One of 28 spots is 18 ft off. 9th St is labelled twice. Nothing is shown south of Vine yet. |
| 7 | moved about 16 ft | 4.8 | 3.7 | 19 | moderate-high | Corrected position, at Sanborn's own scale. Spots near 6th Ave are 6 to 10 ft off. 9th St is labelled twice. It covers the ground where 12 printed its Younkers fire-protection note. |
| 8 | moved about 45 ft | 19.9 | 1.5 | 9 | moderate-high | Corrected position, at Sanborn's own scale. The old one squeezed the sheet. Only nine clear spots on the ground shown. A small wall diagram for 409-411 Court Av, printed in the east margin, is not shown. |
| 11 | moved about 100 ft | 62.4 | 1.9 | 26 | moderate-high | Corrected position, at Sanborn's own scale. It was approved while stretched and about 10 ft off. Walnut and High now run straight into 6, 12 and 28. One of 26 spots is 11 ft off. 11th St is labelled twice. |
| 12 | not moved in this batch | 10.9 | 1.5 | 21 | moderate-high | Gives up its bottom margin to 7 and meets the corrected 11 at 8th St. Its Younkers fire-protection note was printed over ground that 7 draws, so the note now shows only on the Full Map. High St joins at a slight angle to 24. |
| 45 | original position | 1.2 | 1.2 | 11 | moderate-high | First display at the original position. No clear check on the west edge at 22nd St. |
| 46 | moved about 27 ft | 17.8 | 4.1 | 12 | moderate | Corrected position, at Sanborn's own scale. One of twelve spots is 21 ft off, near the south edge. Nothing is shown east or south of it yet. |
| 61a | moved about 20 ft | 5.7 | 1.5 | 17 | moderate-high | Corrected position, at Sanborn's own scale. The old one squeezed this strip. 19th St is labelled by 59 only. |
| 61b | moved about 13 ft | 6.4 | 1.4 | 15 | moderate-high | Corrected position, at Sanborn's own scale. One of fifteen spots is 9 ft off, near 16th St at the top. 16th St is labelled twice. |
| 62n | original position | 2.0 | 2.0 | 9 | moderate | First display at the original position, Gillett to Carpenter only. The south part of sheet 62, below Carpenter, stays hidden. |
| 80 | moved about 53 ft | 17.8 | 2.3 | 14 | moderate-high | Corrected position, at Sanborn's own scale. The old one squeezed the sheet. Two spots near Franklin and 10th are about 10 ft off. No clear check along Spring Creek. |
| 154 | not moved in this batch | 14.0 | 1.5 | 8 | moderate | Its west edge now closes the white wedge beside 153 and 181. Only eight spots, none on the Capitol grounds. |
| 166 | moved about 9 ft | 6.3 | 2.3 | 7 | moderate | Corrected position, at Sanborn's own scale. Only seven clear spots. E Walnut is labelled twice, and a scale bar sits in E Vine. |
| 181 | moved about 22 ft | 8.3 | 2.1 | 7 | moderate-high | Corrected position, at Sanborn's own scale. It now meets Pennsylvania evenly. Only seven clear spots on the ground shown. North of Maple, only the blocks west of E 7th are shown. |
| 184 | moved about 10 ft | 4.5 | 1.4 | 9 | moderate-high | Corrected position, at Sanborn's own scale. Page numbers from 184 and 185 overlap at Walker. |

Approved before, trimmed only, pending again:

| Sheet | Was | Feet off, original map | Feet off now | Spots | Confidence | Change and known flaws |
|---|---|---|---|---|---|---|
| 9 | not moved | 5.1 | 5.1 | 24 | moderate-high | Removed the blank margin, compass and partial outlines west of 4th St that lay over 8.  |
| 26a | not moved | 72.6 | 8.5 | 18 | moderate-low | Removed the margin, scale bar and partial outlines south of High and Grand that lay over 11.  |
| 182 | not moved | 21.5 | 4.8 | 27 | moderate-low | Removed the margin west of Pennsylvania that lay over houses and a church on 181.  |

Sheets 11, 12 and 154 were already pending from batch 1, so they sit in the first table. 12 and 154 did not move in this batch; only their edges changed.

## Sheet 11

It was approved while stretched and about 10 ft off. At Sanborn's own scale it averages 1.9 ft at 26 spots. Its neighbors agree: Walnut joins 6, High joins 28, and its lines meet 12 within about 5 ft. The approved position is saved in `before` in [11.json](11.json) and in the saved approvals. The checker verifies both positions.

## Hidden text

- 12 prints a Younkers Bros fire-protection note south of Walnut, on ground where 7 draws buildings. Showing both makes both unreadable. 7's buildings win. The note remains on the Full Map.
- 8 prints a section drawing of the wall at 409-411 Court Av in its east margin. It is a diagram, not a building. 9 draws the real block there.

## Checks

- `chk.py`: the only lost-building flags are that wall diagram and the part of 62 south of Carpenter, which is not shown. Lost ink is page margins, scale bars and duplicate labels.
- 9 and 182 had margins over real buildings on 8 and 181, including a church. Those margins are trimmed.
- Viewer integrity, renderer fixtures, 136 Python tests and 77 historical hashes pass.
- The checker accepts a moved, previously approved sheet only for 11.

## Not done

- 71a fits only moderately (about 4 ft, with two lines 11 ft off). 5, 2, 36, 40 and 67 have mixed evidence. See the [full scan](../20270101-batch-1/all-sheet-scan.json).

## Rollback

Follow [batch 1's rollback](../20270101-batch-1/README.md#rollback). For 11, restore `before.currentAnchors` as well. Return to control `20270101a` to undo only this batch.
