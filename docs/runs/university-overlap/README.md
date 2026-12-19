# University · decision after 80b6146

**No publication.** 67 stays experimental, 49 and 65 locked. The two Safari rows below compare complementary masks with approved 49 versus diagnostic 49. The 67 anchors are identical. No geography on the published map has changed.

| Approved 49, diagnostic masks | Proposed local test | 7th and 12 ft alley |
|---|---|---|
| ![Jog](locked.jpg) | ![Aligned](proposal.jpg) | ![7th](seventh.jpg) |

**Reversible alternative for Tyler.** Use [north.json](north.json) similarity.anchors for 49 and [refined-seam.json](refined-seam.json) clip67/clip49 only together with the [withdrawn 67](../../../data/controls/sheet67-pending-20261219.json). Restore approved.anchors and remove both trial masks and 67 to roll back. No recommendation to replace 49 yet. Fit used the two northern parcel corners and Laurel south pair. The repeated houses, shed and alley sides were excluded from fitting but previously examined. Seven relative offsets fall from 15.9–17.4 to 0.2–2.1 ft. Ties to 41 stay within 8–11 ft. The 66 alley still misses by 13–17 ft. The west block 7 checks deteriorate from 12.5/15.9 to 17.7/16.4 ft. Investigate whether the alley at 9th changed and verify the 6th frontage before approval. At 7th/Day, parcel 1749544 ends on a strip giving only 24.8 ft to the opposite line. 1735678 vertex 2 gives 49.4 ft, consistent with printed 50 ft and 4.6 ft trial residual. Same cadastral family throughout, no survey guarantee.

**Workflow.** The archived first check compared frontage continuations, not actual duplicate buildings. No evidence every earlier method assumed edge contact. Index map 02629_01_1901-0000 shows colored responsibility areas, not the repeated strips. See [16 local leads](neighbors.csv) and adjacent printed sheet numbers. Read both volumes' 0000 and ind1 with index.py. Volume 2 includes disjoint patches. Index colors, street ranges and specials narrow searches without certifying precise boundaries.

Intersect normalized polygons in projected space, match repeated geometry first, then partition only the shared area. 67 supplies the northern houses and the transverse alley label. 49 supplies the southern houses and shed. The seam turns along 6th. Keep the source scale and page references accessible in original scans. Disable PBX on deliberate masks. Exact mathematical partition still gave five transparent pixels near 7th at z20. The refined course and one source-pixel allowance on 49 removed those holes. All four paired z19/20 crops matched exactly across cold and warm sequences including z17. This allowance is specific to the tested corridor. Check both source assignments and raster coverage for every new seam.

**47** retain original diagnostically. Upper and Cottage checks 1.6–2.7 ft, Laurel 4.8–8.3 ft, southern diagonal unresolved. **48** defer. Central ties 1–2 ft, Enos 12–20 ft, tentative Day endpoints 54–72 ft in redeveloped parcels. Neither translation transferred. 65's locked lower scale and sheet reference overlap buildings on both. A coordinated display change needs Tyler's review before showing these together. Preserve the scale separately from geographic content.

| 47 under approved scale | 48 north of Enos |
|---|---|
| ![Conflict](scale.jpg) | ![Overlap](enos.jpg) |

Reproduce with prior University cache, local.py, assess.py, north.py, seam.py, then browser.py with each of refined, cold, south, approved, similarity. Pass the five temporary output directories in that order to verify.py. The longer approved sequence timed out after eight frames, including locked.jpg. The shorter south replay completed. Samples are JPEG copies of loopback Safari frames from lab HTML and public LOC imagery. No new public viewer.
