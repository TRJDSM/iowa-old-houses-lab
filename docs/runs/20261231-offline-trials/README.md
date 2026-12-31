# Offline correction trials

Research input `4f06d364e4c28f1b9a514bb698206387fa50bae9`. The fixed list covered 18 deferred placements. Python replayed 52 models on 17 placements in 0.54 s wall time including startup on Linux. Sheet 191 has two labeled checks but only Walker in the archived reference score. It was skipped. No live map changes.

## Inspect 183 first

The nine fit points are around Walker and Maple. All 11 previously seen checks farther south improved under the affine trial. The worst remaining error was 1.33 m. The two vectors across Walker at E 11th, measured against the parcel separations with 192 fixed, improved from 7.89 to 0.76 m RMSE. These opposing corners must remain apart. Both south corners were fit points. Sheet 192 is deferred and the parcel source is shared, so this is a consistency check only.

The [older diagnostic](../../../data/history/2026-12-17/previews/183-similarity.jpg) shows the missing details at the west edge between Maple and Lyon. Its cyan lines belong to an older fit. Eight small boxes around printed detail have all four corners inside the draft mask and none has all four inside the original. All eight are also within the projected footprint of 182. This does not establish that 182 shows the same buildings. Inspect both scans, verify pre-freeway boundaries and check rendered joins, gaps, duplication and small structures before release. Neither 182 nor 183 is currently in Revised.

[Exact 183 trial, source, mask, sample boxes and rollback anchors](183.json). Confidence remains unassessed. Discarding the draft requires no viewer change.

## Comparison in metres

The table shows each lowest replay RMSE and existing confidence. Selecting a minimum across models makes this exploratory. Fit and check groups are preserved. Witnesses outside approved placements can identify problems but cannot establish geographic truth. Off-mask geometric picks may be included. Only saved, supported point pairs were compared. Reductions below picking uncertainty such as 35 do not justify movement.

| Sheet | Confidence | Fit / check | Trial | Original → trial | Warnings |
| --- | --- | ---: | --- | ---: | --- |
| 35 | unassessed | 3 / 7 | shift | 2.29 → 1.94 | needs join evidence |
| 80 | unassessed | 8 / 4 | rigid | 4.72 → 10.74 | no overall gain, local regression, needs join evidence |
| 160b | moderate-low | 3 / 3 | shift | 4.09 → 6.41 | no overall gain, local regression, needs join evidence |
| 162 | unassessed | 6 / 8 | affine | 3.74 → 0.57 | join regression, check neighbor 163 |
| 163 | unassessed | 6 / 5 | similarity | 4.74 → 3.23 | local regression, needs join evidence |
| 183 | unassessed | 9 / 11 | affine | 7.13 → 0.87 | needs join evidence |
| 191 | moderate | — | skipped | — | archived check list differs (1 retained) |
| 192 | moderate-high | 4 / 4 | shift | 0.82 → 1.48 | no overall gain, local regression |
| 196 | moderate-low | 4 / 3 | shift | 4.29 → 2.62 | needs join evidence, check neighbor 190, check neighbor 198a |
| 199 | moderate-low | 4 / 4 | similarity | 5.03 → 4.29 | local regression |
| 208a | moderate | 3 / 4 | similarity | 1.16 → 1.02 | local regression, needs join evidence, shared parcel IDs |
| 208b | moderate | 3 / 3 | similarity | 0.59 → 0.59 | local regression, needs join evidence, shared parcel IDs |
| 213a | moderate-high | 3 / 3 | shift | 0.50 → 0.59 | no overall gain, local regression, needs join evidence |
| 226 | low | 5 / 6 | affine | 19.34 → 2.56 | local regression, needs join evidence, check neighbor 225 |
| 227 | moderate-low | 4 / 4 | shift | 5.37 → 5.71 | no overall gain, local regression, needs join evidence, check neighbor 224 |
| 228 | moderate | 4 / 3 | shift | 0.69 → 1.65 | no overall gain, local regression, needs join evidence, check neighbor 225, shared parcel IDs |
| 237a | moderate-high | 4 / 3 | shift | 1.39 → 1.81 | no overall gain, local regression, needs join evidence, check neighbor 239 |
| 237b | moderate-high | 4 / 3 | shift | 0.66 → 0.37 | needs join evidence, check neighbor 240 |

## Repeat offline

Use the lab Python environment in this revision. The first command needs only tracked numerical inputs. The second also reads the two archive members and prints a temporary local PNG path. No scans are uploaded. The two upper panels compare the unmasked scans at original 182 and trial 183. The lower panels compare only the original and draft static masks on trial 183. These are diagnostic images before any browser clipping.

```sh
~/oih-env/bin/python -B scripts/offline_trials.py
~/oih-env/bin/python -B scripts/offline_trials.py 183 --west-preview
```

Use `--json` to retain full trial data locally. Neither command invokes Codex. The numerical timing excludes manual feature identification, imagery, review and publication. The archive preview was tested on synthetic JP2 members. The owner's actual archives and the viewer remain untested here.
