# Des Moines Sanborn, 1891

Choose 1891 Sanborn in Old Maps on review.html. Use the second layer control to compare with 1901 Revised Only. The online viewer requests tiles only within the published bounds and leaves the 1901 records unchanged. The provider serves the imagery. If the provider rebuilds the mosaic, compare tiles.json with [current TileJSON](https://oldinsurancemaps.net/map/sanborn02629_002/main-content/tilejson) and update the pinned URL in review.html after checking coverage.

## Source and recovery

[OldInsuranceMaps record](https://oldinsurancemaps.net/map/sanborn02629_002) • [Library of Congress, Geography and Map Division, Sanborn Maps Collection](https://www.loc.gov/item/sanborn02629_002/). Georeferencing by nolancrees and acfc. Preparation by WallyKitty, nolancrees and acfc. [CC0 data agreement](https://oldinsurancemaps.net/data-agreement/). Snapshot taken December 20, 2026. The dated mosaic and current session records may differ.

[Original cloud optimized GeoTIFF](https://s3.us-central-1.wasabisys.com/oldinsurancemaps/uploaded/mosaics/sanborn02629_002-main-2023-09-10__8Nnykz.tif) is 1,277,835,036 bytes, EPSG 3857, 278016 by 248064 pixels. Use a windowed reader such as QGIS. Keep the raster outside Git. For the three part private backup on macOS, run these commands together in the folder containing all parts. Use an empty destination.

    cat DSM1891.tif.part0 DSM1891.tif.part1 DSM1891.tif.part2 > DSM1891.tif
    shasum -a 256 DSM1891.tif

Expected SHA256 is a33dcb6661c2841bfe4f238e28be5f6ccbb11dabfa02e80ff82b5255f638905f.

## What we can reuse

* layers.json links 68 main regions to cropped images, source boundaries and individual GeoTIFFs. The key map is excluded. Match by geography and region ID. Sheet numbers do not establish correspondence across editions.
* masks.geojson contains the 65 trims. Pages 20 [2], 24 [3] and 41 [2] lack masks. Check their individual layers before concluding there was an empty lot or a gap. Recheck every trim against small structures on both editions.
* sessions.json preserves 88 successful main region sessions. controls.geojson uses only the highest successful session ID per region, giving 318 image and geographic point pairs. Coordinates are longitude and latitude. Image points belong to the corresponding 1891 region. Reidentify the landmark on 1901 before using any coordinate.
* 65 regions use a first order affine transformation (poly1). Pages 2, 4 and 16 [1] use thin plate splines (tps). Start with an affine fit. Compare local warping only where independent checks show systematic error. A spline can fit selected points while bending lot lines between them.

## Validation

Run python3 score.py here with NumPy installed to regenerate validation.csv. For each affine region with at least four points, predict each point from the others. Convert Web Mercator distances to approximate ground feet at the point latitude. The median of the 52 region medians is 12.9 feet. Page 41 [4] reaches 216 feet by this measure. Nearly collinear training points can inflate that result. Blank scores indicate three point fits or spline regions. This measures internal consistency, not field accuracy. A shared geographic offset could go undetected.

For a pilot, compare the 1891 coverage with approved 1901 blocks. Check corners of enduring masonry buildings and street intersections against parcel boundaries, surviving house pins and early aerials. Hold landmarks back from fitting and record offsets in feet. Check seams and alleys separately. Use verified matches as candidate anchors only. Do not transfer page transforms, automatic approvals or inferred building dates.
