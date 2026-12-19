# Human review correction · December 19 UTC

Withdrawn on ed2798e. Use sources.py and compare.py as before (the earlier scores reflect 28bffed5). joint.py loads the submitted trials explicitly. live_seam.py uses the exact earlier viewer with diagnostics appended on loopback. retest.py split compares isolated alternatives. Never install the diagnostic 49 anchors.

At 41.5994531, −93.6275091 Safari showed duplicated houses, a detached shed and alley walls at zoom 19/20/19. Both 2400-wide images loaded. The two z19 frames matched exactly. No static masks. PBX retained the shared band (67 bottom 98.58%, 49 top 1.42%). A different start gave 98.94% and 1.07%, also overlapping. Darken draws both. A disconnected mask cannot repair a shifted street. No third layer contributes here.

North parcel checks place 49 about 16 ft east and 6 ft north. The repeated 1161 brick portion, shed and opposite dwelling differ by 15–16 ft east, 5–7 ft north. Full JP2 details confirm a small 8th frontage step. Test only: translating 49 about 16 ft west and 5.6 ft south, preserving 67, plus splitting at the common lot line and alley restores the houses and shed in Safari. But a narrow crack remains near 7th and seven of eight prior 49 checks worsen. Revisit the 7th/Day road-strip vertex and 6th widening before considering a separate replacement. No change recommended to 49. Keep 67 experimental.

On 65 a/c are one physical drawing. b ends at y563 over the compass. The excluded framed section at y~566–1770 is real geography. The apparent continuation at y1571 is a lot division, **not** the 22 ft alley. That alley meets the opposite side at y1432. Compare University and the alley mouth on the east side of historical 13th in both depictions. Register the inset by source translation (−407,+1226) on the unified main drawing. Check west frontage and lot sequence separately. The printed name changes across University. The 1896 pin near Gospel Temple cannot establish foundation identity.

Original a/c split versus unified: after a common similarity, the scanner cut is exact but Safari PBX removes 2.5% on the right of c, slicing 1198 and 1194. Use one main image. The adjacent 47 overlay has a blank top apron with a large 65 crossing the houses. It needs its own edge at the 22 ft alley if ever displayed together. It is absent from Revised. The 47 anchor checks at the alley improve from 11–17 ft to 2–5 ft. Preserve small structures along both sides.

## Safari evidence and resumption

**67 remains deferred.** Inspect block 2 between historical 8th and 7th at the 16 ft alley, near 1161 and the small labeled shed. Same center and zoom 19. Run live_seam.py, retest.py actual, retest.py split respectively. The middle image leaves an alley jog roughly as wide as the alley. The right image uses temporary test geometry for 49 only. No public edit of 49 is justified.

| Submitted | Remove repeated strip only | Diagnostic 49 plus source seam |
|---|---|---|
| ![Overlap](overlap.jpg) | ![Alley offset](mask-only.jpg) | ![Trial only](trial49.jpg) |

**65 submitted together at 8bc1c00.** Run compose.py then verify65.py with the review HTML path, optionally followed by reverse. The main and inset are drawn separately from the same full LOC source, with fixed outlines limited to the linked Revised drawing. Their original canvas crops remain in Full Map. Historical 13th south of University follows the alignment of 14th to the north. Inspect the church tower, 1199 across the street, the houses marked 1198/1194 at the old crop cut farther east, the small western yard structures near 1176/1174 and the alley toward 47. Sheet 65i is a search alias for the inset in this linked submission, not a new baseline entry or separate approval. 65b remains available in Full Map.

| Separate crops, unified geometry | Joined drawing | Gospel Temple |
|---|---|---|
| ![Crop loss](split.jpg) | ![Joined](joined.jpg) | ![Inset](temple.jpg) |

Ten parcel transfer distances on the main drawing span 1.1–3.6 ft versus 2.3–16.3 ft with the former submission. One University fitting point still differs by 7.7 ft. Inset frontage comparisons range 0.6–6 ft. These are exploratory same-lineage checks. Two initial vertex indices picked the adjacent frontage division (vertex-audit.json). Corrected to the south endpoints in composition.json without changing geometry. No foundation accuracy claim.

The images are compact JPEG copies of Safari canvas samples from public LOC Sanborn images, with transparency shown as black. The loopback tests used the actual lab HTML and live imagery with test navigation appended. Zoom 19 and 20 both loaded 2400 pixels. Returning from zoom 17 restored the cut and church views identically. Five of six paired frames matched exactly. The western yard differed by one CSS pixel of whole-frame vertical movement with identical interior after registration. No evidence of load-dependent loss in these samples. Continue to protect the scale and hydrant marks along the southern edge. Before adding 47, resolve **both** aprons together along the alley. Never include its top index number over the dwellings.
