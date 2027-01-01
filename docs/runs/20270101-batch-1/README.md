# Batch 1 · January 1, 2027

Twelve new sheets are on 1901 Revised, and six approved neighbors were trimmed. All 18 are **pending owner review**. 124 visible: 106 approved, 18 pending. Full Map and pins are unchanged. Tyler's rules: [handoff](../../HANDOFF.md).

[Decisions, old and new edges, prior status](decisions.json) · [new positions](positions.json) · [display control](../../../data/controls/revised-edge-repairs-20270101a.json) · [saved approvals](../../../data/controls/reopened-approvals-20261231.json) · [scan of every unfinished sheet](all-sheet-scan.json)

A spot is one clear modern block edge (2017 parcels) compared with the printed line. Feet off is the average over the same spots at the old and new positions, including bad ones.

| Sheet | Position | Feet off, original map | Feet off now | Spots | Confidence | Change and known flaws |
|---|---|---|---|---|---|---|
| 12 | moved about 15 ft | 10.7 | 1.6 | 22 | moderate-high | Corrected position. The old position stretched the sheet; it is now at Sanborn's own scale. High St joins at a slight angle to 24. The Younkers note south of Walnut stands alone until sheet 7 is added. |
| 48 | original position | 7.2 | 7.2 | 16 | moderate | First display at the original position. 47's wide margin is trimmed off it. Lots along 9th St sit about 20 ft off because Sanborn drew the last half block narrow. 65's printed 48 and library stamp still show over Enos Ave. |
| 57a | original position | 2.3 | 2.3 | 8 | moderate | First display at the original position. 24th St is labelled twice. No clear check along 25th St. |
| 59a | moved about 21 ft | 10.0 | 4.4 | 8 | moderate | Corrected position. The old one stretched this strip sideways. Houses it shares with 60w now land within about 2 ft. One of eight spots is 22 ft off, north of Clark. 21st St is labelled twice. |
| 59b | moved about 8 ft | 7.5 | 4.6 | 7 | moderate | Corrected position, at Sanborn's own scale. One of seven spots is 19 ft off, north of Clark. Houses shared with 60e differ by about 5 ft. 20th and 21st St are labelled twice. |
| 59c | moved about 8 ft | 2.9 | 1.6 | 9 | moderate | Corrected position, at Sanborn's own scale. 20th St is labelled twice. Nothing is shown south of it yet. |
| 60e | original position | 2.5 | 2.5 | 6 | moderate | First display of the block from 21st to 20th only, at the original position. The block from 20th to 19th stays hidden. Sanborn squeezed 20th St, so its houses land about 27 ft west of the same houses on 59c. |
| 152 | moved about 19 ft | 10.9 | 3.3 | 14 | moderate-high | Corrected position. Hydrants and street lines on E 5th now meet 153. One of fourteen spots is 20 ft off, by the railroad. E 5th St is labelled twice. |
| 154 | moved about 23 ft | 14.0 | 1.5 | 8 | moderate | Corrected position. It now meets 153 at Pennsylvania and 163 at Walnut. Only eight spots, none on the Capitol grounds. |
| 161 | moved about 8 ft | 4.8 | 1.0 | 27 | moderate-high | Corrected position. Tracks now run into 162. One spot near the river is 11 ft off. The riverbank has no check. |
| 163 | moved about 23 ft | 13.0 | 3.3 | 16 | moderate-high | Corrected position. It was 26 ft from 162 and now meets it within about 4 ft. The white gap at Vine is closed. No clear check east of E 8th. |
| 169 | original position | 6.6 | 6.6 | 13 | moderate | First display at the original position. Its tracks and lot lines meet 171 within about 1 ft. Three spots by the river along S.E. 1st are 15 to 22 ft off, perhaps because the street changed later. Two attempts to move the sheet did not improve it. |

Approved before, trimmed only, pending again:

| Sheet | Was | Feet off, original map | Feet off now | Spots | Confidence | Change and known flaws |
|---|---|---|---|---|---|---|
| 11 | not moved | 64.1 | 10.2 | 22 | moderate-low | Removed the margin and partial outlines east of 8th St that lay over 12.  |
| 47 | not moved | 6.0 | 6.0 | 17 | moderate-high | Removed the wide blank margin east of 11th St that lay over 48, with its printed 48 and its copy of Lincoln St.  |
| 60w | not moved | 0.4 | 0.4 | 6 | moderate | Gives up the strip north of Carpenter where 60 leaves out three houses and three sheds that 59 draws.  |
| 66 | not moved | 3.1 | 3.1 | 22 | moderate | Removed the bottom margin, scale bar and printed 48 that lay over houses on 48.  |
| 162 | not moved | 6.5 | 0.9 | 19 | moderate-high | Removed the margins west of the alley and north of Walnut that lay over 161 and 152.  |
| 171 | not moved | 8.2 | 3.6 | 9 | moderate-high | Removed the printed 171, the compass and the margin west of S.E. 3rd that lay over 169.  |

## Method

Sanborn drew at 50 ft to the inch, so every full scan should be about 0.1403 m per pixel both ways. Several old positions stretched sheets to fill blocks. `tools/std.py` rebuilds a sheet at that one scale and only slides and turns it onto the block edges. On 12 and 59a a free fit found the same scale by itself. `tools/ovl.py` measures how far apart two sheets draw the same houses or lines, which the fits never use: 59a to 60w 0.7 m, 59b to 60e 1.6 m, 169 to 171 0.4 m, 162 to 163 from 8.1 to 1.2 m.

Kept at the original position because the fixed scale was no better: 48, 57a, 60e, 169.

## 47's margin

47's edge is pinned in the viewer's margin exception. That block is unchanged. One later line lets an edge repair replace 47's edge, and the checker pins that line.

## Checks

- `tools/chk.py` found that 60's top edge leaves out three houses and three sheds that 59 draws, so 59a keeps that ground and 60w was trimmed. The building flags left are other strips of the same page, shown by 57b, 57c, 59a to 59c and 60w. The exception is the 20th to 19th block of 60e, which was never shown.
- Viewer integrity, renderer fixtures, 136 Python tests and 77 historical hashes pass. One pipeline test assumed 47 is approved and now follows the tracker.
- The checker now compares re-expressed anchors with the recorded current position, since a part can now be both moved and shown from its whole scan.

## Found, not done

- Approved 11 averages about 10 ft off at 22 spots and looks stretched, like 12 was.
- 60e's 20th to 19th block needs its own placement key.

## Rollback

For approved sheets restore `displayBefore` and the `before` fields, and move the record from the saved approvals back to the lock. For new sheets restore `before` and the original anchors, and remove the key from `REVIEWED1901` and `edgeRepairs`. Update the checker, note and `reviewBlob` on both sites.

## Running the tools

From an empty folder containing `img`, `out` and `dc` folders and an `all.json` of `{}`, run the scripts in `tools`. `OIH_WORK` overrides the folder. `cut.py` also needs `positions.json` copied there as `mv.json`. They fetch Library of Congress scans and Iowa parcels. Do not commit either.
