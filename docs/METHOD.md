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

## Current status
Viewer source parses successfully. Browser runtime and GIS exports have not yet been tested. There is no optimization engine or corrected map in this initial commit series. GitHub Pages must be enabled separately if not already configured.
