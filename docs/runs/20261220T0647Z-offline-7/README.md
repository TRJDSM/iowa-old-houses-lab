# Phase 7 · offline batch and research priorities

Started from `a0d7c7590e6f5d2ca12eff3869452c1c8e2d39be` on
`research/second-run-preparation`. The [batch workflow](../../PIPELINE.md#offline-collection-batch)
replays existing evidence. Historical evaluation picks were already exposed,
and modeled gains remain exploratory. Sheet 47 still awaits formal recording
of its human approval in a separate operation.

## Proposed Phase 8 entries

Start with 175/176. Both are unprotected, the western seam has 12 comparable
point definitions, and the archived 176 comparison gives a specific Shaw
regression to investigate alongside the aggregate gain. Then investigate
165 with 156 and 166. Treat the retained originals as real outcomes and
each neighbor as a comparison geometry with its own historical uncertainty.
These are two connected groups supported by recorded same-feature picks.
The archived reports, first-run register and original [LOC Volume 2](https://www.loc.gov/item/sanborn02629_004/)
give the starting references.

| Exact placement key | Evidence and open question | Next measurement |
| --- | --- | --- |
| `g02629190102:02629_02_1901-0176:` | Deferred. Eight Shaw checks give 11.40 m original RMSE and 5.07 m for archived similarity, with SE 13th/Shaw SW worsening from 4.83 to 7.01 m. Scott and Maury contributed fit observations. The eastern diagonal and common parcel registration remain unresolved. | Use a separately registered historical reference and dated plat or street records to establish the SE 14th diagonal and Shaw rights-of-way. Pick distributed checks on the east and south, then measure the SE 13th/Shaw SW regression and independent evidence for scale along both axes. |
| `g02629190102:02629_02_1901-0175:` | Retained original, with a favorable historical screen from Raccoon to Shaw. The 12 shared SE 11th point definitions have 15.61 m current relative RMSE and use approximate saved picks. Absolute support for 175 is missing. | Re-identify the two alley edges, track crossing and Scott/Shaw block edges independently of the hydrant symbols. Check west and east blocks of 175 in a separate historic frame and record signed offsets for the outward joins. |
| `g02629190102:02629_02_1901-0165:` | Deferred. Six historical checks near Court and Vine give 10.03 m original RMSE and 1.93 m for archived rigid. The first-run log records a 0.38 to 8.21 m regression at E 13th/Walnut against 156. Continuity of lots near the Capitol and symbol identity remain uncertain. | Across E 12th–13th, establish dated parcel or right-of-way edges at Walnut, Court and Vine. Pick matched north and east boundary features away from the fit blocks, including the E 13th/Walnut block limit separately from the red symbol. Keep 155 and 164 as outward checks where identity survives. |
| `g02629190102:02629_02_1901-0156:` | Retained original after a visual screen of Grand, Capitol and Walnut frontages. The two incoming 165 ties give 4.31 m current relative RMSE. Independent absolute support is absent. | Verify the E 13th/Walnut northern block limit and opposite frontage from dated records. Measure the same physical edge on both scans, plus a separated Grand or Capitol check for the retained original. |
| `g02629190102:02629_02_1901-0166:` | Deferred. Five incoming 165 ties along E 13th give 10.09 m current relative RMSE. Apparent changes in street angle toward 167 leave the eastern boundary unresolved. | Pick Court and Vine rights-of-way and parcel frontages on both sides of E 13th, then add an independent sight line or dated angular control on the side toward 167 before trying an adjustment. |

Sources for 175/176 and 156/165/166 respectively are the
[second east screen](../../../data/controls/east-screen-02.json) and
[first east screen](../../../data/controls/east-screen-01.json). The
[first-run log](../../run-2026-12-17.md) records the E 13th conflict.
The [Phase 5F replay](../20261220T0245Z-east-5f/README.md) already showed that
all archived adjustments in the 162/163/172 cluster worsen at least one
internal tie. Revisit that cluster when independent Court, Walnut and Vine
controls are available. 155 and 164 have documented Capitol-area alterations,
so begin with surviving joins and move to those two only when the dated
evidence supports the identities.

A researcher still needs to distinguish the original physical features from
schematic symbols, date street and parcel changes, establish independent
reference registration, bound uncertainty, and freeze fresh spatially separated
fit, selection and evaluation groups. Inspect vulnerable original ink at each
tested boundary and use targeted Phase 6C rendering where compatible evidence
exists. A human must assess any retained-original or correction decision and
record approval separately.

## Validation

The full Intel Ventura run processed 260 unique keys in 2.958 seconds.
The collection report was 1,174,638 bytes and the queue 25,347 bytes.
The largest child peak RSS observed across the batch and individual
cross-check commands was about 102 MiB. The batch wrote its reports outside
Git. The cache, archive inventory and viewer passed the offline audit.

| Diagnostic | Coverage |
| --- | --- |
| Evidence inventory | 177 keys with resolved indexed evidence, 18 with unresolved identity only, 65 with no mapped evidence |
| Current-anchor geography | 9 historical exploratory results, 34 unsupported formats, 5 unresolved identities, 212 missing |
| Saved study grid | 2 historical replays, 258 without a compatible replay |
| Static clipping | 260 measured footprints |
| Saved feature clipping | 2 placements with PBX replay, 258 without a replay |
| Complementary clipping | 2 historical cases replayed |
| Neighbor seams | 507 distinct pairs. 16 measured exploratory, 461 static contact only, 25 unsupported measurement formats, 5 historical leads only. 38 placements have no pair lead. |

All categories recorded zero execution failures. The tracker counts were
14 approved, 38 retained original, 102 deferred, 5 rejected and 101
unexamined. The batch reproduced the same formal protection set and the
separate pending review flag for 47. Before and after hashes agreed for 261
tracked viewer, data and historical evidence files. The archive audit reads
inventory metadata. The historical integrity verifier checked 77 preserved
hashes and 149 historical attempts.

The 165 subset agreed with the full run. Individual commands reproduced
165 static clipping and absolute scores, the 156/165 seam summary,
the Sheet 28 grid score, the recorded May clipping and the 49/67
complementary coverage. The Phase 2 collection screen matched the repeated
point and seam counts. SIGINT after 12 placement checkpoints left all 12
intact. A changed exact-key selection was refused. The original selection
resumed in 3.319 seconds and produced byte-identical reports. Focused tests
also cover changed input fingerprints, failure preservation and checkpoint
digest validation.

All 109 Python tests, Node renderer tests, viewer integrity, historical
verification, offline audit and dependency check passed. The batch leaves
fresh rendered visibility and complete building coverage unknown for all
260 placements. Browser evidence remains scoped to the recorded Phase 6C
observations.
