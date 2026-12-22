# Preliminary owner review — screened originals (batch 3)

2026-12-20. Tyler authorized review of the remaining 21 retained-original placements using preserved evidence and publication to both Revised maps. 20 are provisionally selected at the exact original anchors. No new fits, masks, geographic certification, or approvals. 34 protected placements remain unchanged. Original Full Map and pins unchanged. 

Most entries have only saved qualitative frontage checks. Phase 8A provides additional street-scale support for 175, but the 176 join is unresolved. Phase 8B supports 156 at the tested grid, not all lot edges; 167's Court join with deferred 166 differs by about 4.4 m. Split-sheet entries do not imply approval of unlisted parts. 

| Placement | Preserved evidence | Known limitation / prior decision |
| --- | --- | --- |
| 15 | [Screen](../data/controls/south-screen-01.json) | Woodland and High agree across the 19th and 20th area. Preserve both. Check the altered park edge near Ingersoll separately. |
| 16 | [Screen](../data/controls/south-screen-01.json) | High and Linden frontages line up. Keep the regular grid and review the Grand diagonal against earlier imagery. |
| 18 | [Screen](../data/controls/south-screen-01.json) | Grand, Locust and Walnut edges agree. Keep them and verify the western Mulberry gaps against earlier block records. |
| 54a | [Screen](../data/controls/north-screen-02.json) | University, Brattleboro and Cottage Grove edges agree across the split. Keep this placement. Verify a continuous shared line with 54b before changing either. |
| 57b | [Screen](../data/controls/north-screen-02.json) | The straight Clark and Forest frontages align closely. Confirm continuity at the altered bend to the north before fitting. |
| 57c | [Screen](../data/controls/north-screen-02.json) | Both sides of this narrow strip agree across the Clark and Forest blocks. Check the 57b boundary before adjusting either. |
| 64s | [Screen](../data/controls/north-screen-02.json) | South strip grid aligns through the rotated mask. Keep the orientation and verify the join with 64n before any movement. |
| 68 | [Screen](../data/controls/north-screen-02.json) | Indiana, Creighton and University grid matches well in the north. Keep it fixed and verify former divisions in the redeveloped south. |
| 84a | [Screen](../data/controls/north-screen-02.json) | Franklin and Jefferson agree along the main mask. Preserve the grid while checking 84b separately. |
| 153 | [Screen](../data/controls/east-screen-01.json) | Grand, Locust and central block sides align well. Preserve them and check the oblique eastern street before any change. |
| 156 | [Screen](../data/controls/east-screen-01.json) | Grand, Capitol and Walnut frontages are close. Preserve the E 13th join until the 165 conflict is understood. |
| 160a | [Screen](../data/controls/east-screen-01.json) | Most Des Moines, Grand and Capitol frontages agree. Verify the eastern diagonal with 160b and the west join with 159 before adjusting. |
| 167 | [Screen](../data/controls/east-screen-01.json) | Court and Vine block edges and the bend below Walnut look close. Preserve them. Check the changed diagonal frontage separately. |
| 168 | [Screen](../data/controls/east-screen-01.json) | Walnut and the two street grids above Court agree in the overlay. Verify their junction with 167 before changing either. |
| 173 | [Screen](../data/controls/east-screen-02.json) | Raccoon through Shaw aligns well along both block sides. Preserve pending resolution of 172. |
| 174 | [Screen](../data/controls/east-screen-02.json) | Allen, Scott and Shaw edges agree across multiple blocks. Preserve while checking Raccoon with 172. |
| 175 | [Screen](../data/controls/east-screen-02.json) | The central grid from Raccoon to Shaw agrees. Keep the original while resolving the east join to 176. |
| 177a | [Screen](../data/controls/east-screen-02.json) | Shaw, Maury and Vale rows are close across the main grid. Check the separate fragments first. |
| 186 | [Screen](../data/controls/east-screen-02.json) | Walker through Des Moines fronts agree. Check the eastern join when 187 is available. |
| 188 | [Screen](../data/controls/east-screen-02.json) | Regular Maple and Lyon rows agree. Verify the diagonal east edge and 187 before any shift. |

**Withheld:** Sheet 178, an apparent one-lot offset in its north portion near Shaw; investigate before review. See [East screen 02](../data/controls/east-screen-02.json). Existing status remains retained_original pending new evidence. 

Additional evidence: [Phase 8A](runs/20261220T065623Z-sheets-175-176-8a/README.md), [Phase 8B](runs/20261220T120248Z-sheets-156-165-166-8b/README.md) (research branch only). Starting research `9da6b540c642634f1d684a2a6103aeec35e48d96`, lab main `79ef6522772245e80a7d8659053b30c6713be0df`, main project `6f79f79a8a7fad851618da4a2f35f657aa8260c8`. Exact source data, keys, original anchors, approval locks and viewer syntax verified. No fresh render, full Python/Node regression run or Mac execution. The new entries are pending human review, not certified.

## Per-placement confidence

Qualitative confidence in placement suitability, not probability of exact parcel accuracy. Moderate = useful but mainly visual evidence; moderate-high = stronger measured support with limitations; moderate-low = important unresolved area or join; low = material conflicting screening signal. No high ratings because full property-level and renderer verification is absent. 160a warrants special scrutiny; its directional peak is triage only, not confirmed displacement. All 20 remain pending for owner review.

| Placement | Confidence | Reason |
|---|---|---|
| 15 | Moderate | Two agreeing street edges; altered park edge. |
| 16 | Moderate | High/Linden agree; Grand diagonal unverified. |
| 18 | Moderate | Three agreeing street corridors; Mulberry gaps unresolved. |
| 54a | Moderate | Three agreeing edges; 54b seam unverified. |
| 57b | Moderate | Clark/Forest agree; northern bend uncertain. |
| 57c | Moderate | Both strip sides agree; 57b seam unverified. |
| 64s | Moderate | Rotated strip matches grid; 64n join unverified. |
| 68 | Moderate-low | Northern grid agrees; redeveloped south unresolved. |
| 84a | Moderate | Franklin/Jefferson agree; 84b join unverified. |
| 153 | Moderate | Three agreeing frontages; oblique eastern edge uncertain. |
| 156 | Moderate-high | Phase 8B measured aerial center discrepancies 0.78–2.73 m and two Walnut ties 0.90/1.81 m; lot edges unverified. |
| 160a | Low | Visual alignment but one directional-screen peak at 17.6 m; possibly spurious, not a measured offset. Check split and western joins. |
| 167 | Moderate-low | Visual grid agreement; Phase 8B measured 4.41 m relative Court mismatch with deferred 166. |
| 168 | Moderate | Walnut and two grids agree; 167 junction unverified. |
| 173 | Moderate | Both block sides agree; 172 unresolved. |
| 174 | Moderate | Multiple block edges agree; 172/Raccoon join unresolved. |
| 175 | Moderate | Phase 8A supports central grid and outward joins; east seam with 176 unresolved. |
| 177a | Moderate | Three rows agree; separate fragments unverified. |
| 186 | Moderate | Walker through Des Moines frontages agree; 187 join unverified. |
| 188 | Moderate | Maple/Lyon agree; diagonal east edge and 187 unverified. |
