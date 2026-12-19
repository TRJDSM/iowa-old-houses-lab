# Alignment laboratory

## Baseline and scope
Original production repository: TRJDSM/iowa-old-houses. Frozen source commit: 0366f582ad87092a253ca61d00f490e9d886ed3f; index.html blob e879d2575dd64c9d68e050f62e9c6624d2e5e477. The baseline JSON preserves all 260 entries for 184 distinct 1901 scans. Never edit this baseline in place. The lab viewer deliberately reuses the original SCV canvas renderer, including darken compositing and PBX automatic border trimming. It is a standalone diagnostic viewer, not a full copy of the production website.

## First study area
Sheet 28 and surrounding joins (especially 11, 12, 25, 26, 27, 30 and neighboring sheets). Tyler reports most of 28 looks good except the lower-left area. Preserve its current position until independent controls support a change. A previous experimental fit of 25 and 26 improved local matching but worsened outward joins; rejected. No candidate is accepted or deployed.

## Reference data
Use the viewer's Export study data button. It requests 2017 parcel geometry in EPSG:4326 and aerials from Iowa State GIS Facility (1930s, 1950s, modern), retaining returned EPSG:3857 extents, image dimensions and request metadata. Partial failures are explicitly recorded. Browser CORS and service availability remain unverified. Historical imagery and modern parcels are not surveyed 1901 truth; establish feature continuity and quantify uncertainty.

## Fit and evaluation
Maintain a separate control observation dataset with normalized image coordinates, crop/part identity, source and date, reference coordinate, uncertainty, feature identity and fit/holdout status. Distinguish same-feature cross-sheet observations from independent geographic anchors. Use projected metric coordinates, robust weighted least squares and spatially distributed held-out controls. Compare similarity and affine models; consider piecewise transforms only when documented distortion/insets justify them. Protect verified areas and compare all outward seams, local scale, shear, and complete building and lot coverage. Record absolute and relative residuals separately. A low training error is not a pass.

## Release gates
1. Verify browser renderer at mobile and desktop sizes.
2. Collect actual reference data, confirm CRS and provenance.
3. Reproduce baseline issues using exact sheet identities and masks.
4. Test candidate placements in a separate file; do not overwrite baseline.
5. Review withheld point errors and outward seam regression checks.
6. Obtain Tyler's approval before transferring anything to production.

## Current status (supersedes initial setup notes above)
GitHub Pages is active. The user has successfully exported downtown and Sherman Hill reference data and visually reviewed the full-interface review.html copy. Nine placement entries have positive user visual reviews: 11, 19, 20, 21, 22, 24, 26a, 27 and 28. Preserve the baseline and approved anchors. Sheet 25 remains unresolved. The production repository is untouched. Visual approval is not survey certification; continue checking seams and historical feature continuity.

## Growing correction playbook
- **Consistent displacement:** identify matching named street or lot corners across separated blocks; fit translation and check withheld points. Examples: sheets 27 and 24 (see data/controls/sheet27-corner-test-02.json and sheet24-boundary-test-01.json).
- **One side accurate, another displaced:** test a small rigid rotation about the well-supported area before testing scale or shear. Compare baseline, translation, rigid and similarity results on held-out points and all observable neighboring seams. Sheet 28 is the first visually approved rigid example (data/controls/sheet28-rigid-test-02.json); residual seam discrepancies remain. Do not assume rotation will fix every similar case.
- **Conflicting evidence or suspected scale error:** preserve the original geometry while establishing independent controls around the difficult sheet. Revisit when there is better evidence, as with sheet 25. Do not choose a model solely because it minimizes fitting residuals.
- **Changed streets:** distinguish the paved roadway from the full right-of-way. Use opposite parcel edges and historical imagery where continuity is supported; avoid freeway replacements, widened roads and altered parcels as unquestioned anchors. See sheet20-right-of-way-check.json.
- **Already accurate areas:** preserve existing placements if a new fit does not provide defensible improvement. Line proximity is a screening metric, not proof of historical correspondence.
- For each experiment, record feature identity, reference provenance, original and candidate anchors, fitting and withheld checks, limitations, visual review, and rollback information. Publish promising candidates only in the separate review copy. Update this playbook as new failure modes and successful approaches are established.


## Second-run update — 2026-12-17 (supersedes conflicting earlier operating instructions)
Sheet 49 was published as a medium-confidence translation and visually approved by Tyler on December 17. Ten approvals are now protected by data/approved-anchors.json. The first run's main lesson: distinguish absolute control accuracy from relative joins to uncertain neighbors. Group neighboring sheets where appropriate; independently evaluate historic feature continuity. A meaningful solution and reusable tested method take precedence over a large screening count. Explore new models in scratch, compare against the same holdout evidence, and publish only representable, defensible experimental candidates under docs/AUTONOMOUS-RUN.md. The full-interface lab review.html is the current review surface. The production repository remains untouched. See docs/WORKSTATION.md for cache, storage and recovery.

## Mandatory candidate publication check

Before listing any candidate on Revised 1901, record external geographic evidence and inspect every visible adjoining placement in the actual renderer at two or more property-scale zooms, cold and warm in both directions. Check duplicate buildings, outbuildings, broken alleys, displaced lots, missing structures, clipping, overlapping ink, gaps and load history. Compare isolated scans with the composite. Resolve defects without unsupported geographic distortion. A numerical gain alone fails. Preserve unresolved trials and exact rollback off the review list, distinguishing uncertain neighboring geography from demonstrated display failures. Never change an approval without explicit authorization.
