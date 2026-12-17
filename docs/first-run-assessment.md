# What the first Sanborn run taught me

December 17, 2026 · Retrospective based on saved evidence. No placements were calculated or changed during preservation.

**My main mistake was treating a neighbor's disagreement as a reason to leave the area.** The original rules gave me a good reason to withhold a release. I could still have tested whether the neighbor was wrong. I instead spent too much of the available window opening new sheets, repeating setup and printing intermediate results. I would keep the strict protection for approved placements and change how research time is allocated.

## What the totals mean

The unattended window lasted roughly 41 minutes before the usage stop. The [register](../data/history/2026-12-17/register.json) counts placement parts. A scan can supply several parts.

| Evidence at closeout | Entries | What the record supports |
|---|---:|---|
| Measured tests | 33 | 16 original placements retained, 11 deferred, 5 corrections rejected, 1 candidate published |
| Visual or directional screening only | 114 | 22 retained provisionally and 92 deferred. These screens establish no metric accuracy. |
| Incomplete acquisition | 2 | 159 and 187 timed out. Neither image was evaluated. |
| Total attempted | 149 | 105 in the early GitHub checkpoint and 44 recovered afterward |

The measured reports contain 209 fitting observations, 192 withheld observations and 91 relative seam checks. The counts exclude 11 stored discarded trials. Many points share a street, corner or parcel. They cannot be treated as independent replicates. The selection favored easier grids, so one publication in 33 measured cases does not estimate the yield for the rest of the atlas.

The [original morning report](morning-2026-12-17.md) describes the nine approvals in effect when the run stopped. [Sheet 49 was subsequently approved](sheet49-review.md). The reconciled tracker has 10 approved, 0 pending, 38 retained, 106 deferred including the earlier hold on 25, 5 rejected and 101 unexamined. The original report and historical snapshots should stay frozen.

## Where my evidence was strong or weak

**Sheet 49.** The [translation](../data/controls/sheet49-translation-01.json) lowered withheld RMSE from 13.24 to 3.61 m and improved all 18 sampled joins. I also verified the rendering on desktop and mobile. But two withheld points share parcel 1727590, and two others sit across Laurel from fitting observations. This is persuasive evidence of a common shift with limited independent validation. The 15.94 m residual with 50 and 10.54 m cross-track residual with 67 are still consequential. Treat 49 as a locked placement and investigate its neighbors independently.

**A seam can challenge either sheet or the match itself.** All figures below come from the first run. RMSE is in metres on the recorded holdout, and the local conflicts are individual distances. The research questions are proposals.

| Case | Existing evidence | What I would test next |
|---|---|---|
| [63 and 73](../data/controls/north-screen-01.json) | 73 translation reduced RMSE from 15.93 to 4.14. One Clark and 14th join with 63 grew from 9.32 to 11.98. | Verify the same side of the right-of-way on both scans. Withhold Clark as a whole and assess each sheet against separate outer blocks. |
| [156 and 165](../data/controls/east-screen-01.json) | 165 fell from 10.03 to 3.12 with translation and 1.93 with rotation and translation. The translation moved the E 13th and Walnut discrepancy from 0.38 to 8.21. | Measure 156 independently. The first run retained 156 from screening alone. Check the street width and property line through Capitol redevelopment. |
| [162, 163 and 172](../data/controls/east-screen-02.json) | 172 similarity reduced RMSE from 8.52 to 2.33. The Vine hydrant disagreement rose from 2.31 to 11.20. The two maps show the symbol on opposite sides of the pipe. | Establish whether the symbol represents the same physical location. Compare pipe crossings and track geometry separately. Keep the disputed observation visible in a sensitivity check. |
| [175 and 176](../data/controls/east-screen-02.json) | On 176 the original, translation, rigid and similarity results were 11.40, 12.41, 6.66 and 5.07. All 12 western joins improved with scaling, yet SE 13th and Shaw SW went from 4.83 to 7.01. | Test the printed scale bar, scan dimensions, right-of-way widths and diagonal independently. The west seam alone cannot validate the east edge. |

I would start with **63 and 73** if a later run is authorized. Both already have measured records. They present a specific disagreement that can be tested without first building a new evidence base. Sheet 176 is a useful second challenge because the translation failed and the scale trial still leaves a spatial pattern. Neither recommendation authorizes a new placement.

## Changes I recommend beyond the new policy

1. **Separate screening, model selection and final validation.** I revisited seeds and sometimes changed groups after seeing residuals. For example, the 176 trial regrouped Scott and Maury against Shaw. Mark those results exploratory. Record alternative matches before fitting, freeze whole streets or blocks for validation and reserve a fresh outer block for a final check. If independent checks run out, report that explicitly.
2. **Test competing explanations before adding parameters.** A one-lot mistake often survives orientation matching. Show the two best correspondences, their block sequence and the implied street width. Inspect any pick at the edge of its search window. Repeated lot lines and modern paving are weak evidence of identity.
3. **Make the joint fit answer a falsifiable question.** Compare each original and separate fit with a joint solution on the same held-out geography. Use one weight budget per independent block and separate terms for absolute controls and relative ties. Keep approved sheets fixed. Require independent geographic anchors around the cluster so several sheets cannot drift together. Repeat with each contested tie omitted and report maximum displacement and the worst supported regression. A smaller seam error alone could hide shared drift.
4. **Keep geometry and rendering tests distinct.** The old pre-existing horizontal and vertical scales can differ. Multiplying both by one factor preserves that ratio. Before trying more freedom, compare printed dimensions and scan proportions. Use a scratch renderer for unsupported transforms. Test the unclipped footprint as well as PBX, edge buildings and gaps in the actual lab viewer.
5. **Spend model context on decisions.** I repeatedly loaded long source listings, large montages and verbose numeric output. I also fetched 191–204 without evaluating them. A small command should emit the top disagreements, uncertainty, independent block count, coverage map and paths to full records. Reopen a detailed image only for a specific ambiguity. I cannot attribute a precise fraction of account usage to any one operation.
6. **Treat a verified checkpoint as part of the experiment.** Save the source identity, crop, checksum, software versions, observations and decision before switching clusters. Preserve a separate record for rejected associations. Confirm read-back on GitHub immediately and watch remaining disk and usage headroom. A temporary directory and a generated report were my only copies of too much work. The reset would have cost the lab 44 entries.

For future runs I would track clusters with a resolved cause, independent checks gained, worst local regression, candidates later accepted, time per decision, bytes downloaded and verified remote checkpoints. This makes a well-supported decision to retain an original useful while discouraging a long list of unmeasured deferrals.

See the [preservation record and restore instructions](../data/history/2026-12-17/README.md) for the evidence, source limitations and offline checks.
