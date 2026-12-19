# Phase 5F · saved eastern geometry and synthetic translation

Starting checkpoint 03f152d817c1c0f4f6caf64b8668ccaf50809d86. Offline diagnostic only.
No fresh final evidence, no changes to geography, renderer, masks, approvals or archived trials.
Sheet 47 remains pending. The verified deferred originals are the comparison state.

Compare all distinct archived states for the unsplit 0162, 0163 and 0172 keys
in g02629190102, keeping external neighbors current. Minimize historical evaluation
RMSE per placement and internal and outward RMSE separately for each available
measurement type. Also inspect individual changes including fit controls.
No selection or promotion. Shared 2017 parcel registration, previously examined
holdouts, unpartitioned approximate seams and the disputed Vine symbol rule out
a historical fit. Use only invented geometry for the solver.

Frozen saved inputs (SHA-256)
- east-screen-01.json 95d9ba43114827208afbf3b425966decbcab3ce8049751641094f34493b8d3a9
- east-screen-02.json f8e000dbb4ffbc02348f72d6268dfb4b6666d752d40026c625dd3f08d38ea8a8
- synthetic.json 59d0da43b7c8d6f7e3d1d9e3968c62d9bb98db5db61c5e5668d916d8f79e2fdf

The fixture is self-contained. Expected EN shifts in grid metres are (3, −2), (−4, 6) and fixed (0, 0). Test perturbations are separately snapshotted in memory before solving.

## Comparison

Reproduce with [the two pipeline commands](../../PIPELINE.md#joint-neighboring-placements--phase-5f).
The three exact unsplit keys end in 0162:, 0163: and 0172: in that order.
Current equals baseline and archived original on each. All remain deferred.
162 and 163 have original, translation and rigid states. 172 also has
similarity. The 36 combinations include 12 nondominated cases (0, 1, 2, 3,
15, 21, 22, 23, 27, 33, 34, 35) and 24 dominated cases. Thirty-three improve
multiple objectives. Every change worsens internal point RMSE and at least
one individual tie. Case 33 comes close at 3.723 m versus 3.718 m, a
difference too small to interpret as historical evidence.

| RMSE in grid metres | 0 · unchanged | 3 · 172 similarity only | 35 · rigid, rigid, similarity |
| --- | ---: | ---: | ---: |
| 162 historical evaluation (8) | 3.738 | 3.738 | 1.474 |
| 163 historical evaluation (5) | 4.739 | 4.739 | 3.438 |
| 172 historical evaluation (8) | 8.518 | 2.325 | 2.325 |
| Internal points (4) | 3.718 | 6.622 | 4.139 |
| Internal normal only (4) | 9.465 | 2.958 | 4.164 |
| Outward points (21) | 8.334 | 5.211 | 4.319 |
| Outward normal only (5) | 3.971 | 3.971 | 2.199 |

The three internal pairs have 4, 2 and 2 definitions for 162/163, 162/172
and 163/172. The two Vine line probes between 162 and 172 are distinct.
There are 34 distinct definitions from 34 saved occurrences. External sheets
152, 153, 161, 169, 171, 173 and 174 are all fixed and unapproved. Static
mask exclusions affect 4 internal and 9 outward measurements. Current
ordinary footprints on 163 touch or overlap 153, 154 and 164 without
supported ties. Perimeter coverage and rendered preservation remain unknown.

Case 3 improves all measured absolute checks on 172 but the Vine hydrant
against 163 goes from 2.308 to 11.199 m. Moving both neighbors in case 35
reduces that discrepancy to 5.921 m. The Court hydrant west of E 6th goes
from 1.554 to 5.225 m. Outward Walnut hydrants at E 5th and E 6th worsen by
2.403 and 3.306 m respectively. Two absolute alley checks south of Court on
163 worsen from 1.802 to 4.780 m and 2.368 to 5.228 m. These individual
regressions survive six aggregate gains. Retain the unchanged comparison.

## Decision and limits

No numerical fit on the historical cluster. The 37 absolute observations
(16 fit, 21 historical checks) share the 2017 parcel fabric. Their stated
1.5 m picking uncertainties do not bound common registration or prove 1901
continuity. The seams have no defensible independent weights or fresh
evaluation split. The most useful discriminators would be independent dated
alley and right-of-way checks, an identified Vine main versus the offset
hydrant symbol, and support at the three missing outward contacts.
No new evidence was collected.

Synthetic SVD rank 4 of 4, condition 1.618. Both shifts reproduced within
1e−7 m, grid interpolation discrepancy below 4e−8 m, all encoded residuals
below 1e−6 m. Removing either absolute block leaves insufficient support.
Removing the free-to-free tie isolates a placement supported only by the
fixed neighbor. Neither case gets a proposal. These are mathematical tests
only. No browser inspection, geographic edits, downloads or promotions.
The experiment requires no geographic rollback.

Discovery index — Better absolute averages and worse hydrants may reflect
coupled shifts or symbol displacement. Simultaneous replay reduces the Vine
conflict but leaves Court, Walnut and alley regressions. Keep all three deferred.
