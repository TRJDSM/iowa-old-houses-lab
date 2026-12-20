# Des Moines Sanborn maps through 1957

Select **1957 Sanborn** in Old Maps. To compare, start with 1901 Revised Only or 1891 Sanborn and add 1957 as the second layer. Both opacity controls work independently. Check the publication history before dating a building. The Library of Congress lists volume 1 as 1920 through 1957.

## Sources and coverage

[OldInsuranceMaps contributors](https://oldinsurancemaps.net/des-moines-ia) and the Library of Congress, Geography and Map Division, Sanborn Maps Collection. [Data agreement](https://oldinsurancemaps.net/data-agreement/). The December 20, 2026 snapshot includes the main map regions only. Key maps are excluded. All 449 main regions had masks. That does not imply every block was surveyed. The mosaics were generated in December 2025 and may differ from later edits.

| Volume | Regions | Control points | Regions tested | Median error in feet | Source |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 103 | 463 | 75 | 27.3 | [Map](https://oldinsurancemaps.net/map/sanborn02629_012) · [LOC](https://www.loc.gov/item/sanborn02629_012/) |
| 1a | 90 | 440 | 85 | 17.1 | [Map](https://oldinsurancemaps.net/map/sanborn02629_013) · [LOC](https://www.loc.gov/item/sanborn02629_013/) |
| 2 | 103 | 605 | 99 | 12.1 | [Map](https://oldinsurancemaps.net/map/sanborn02629_014) · [LOC](https://www.loc.gov/item/sanborn02629_014/) |
| 3 | 82 | 391 | 71 | 13.8 | [Map](https://oldinsurancemaps.net/map/sanborn02629_015) · [LOC](https://www.loc.gov/item/sanborn02629_015/) |
| 4 | 71 | 338 | 62 | 19.7 | [Map](https://oldinsurancemaps.net/map/sanborn02629_016) · [LOC](https://www.loc.gov/item/sanborn02629_016/) |

The 834 successful sessions in the main layer records credit toluwaji, lmann, nayers, rchampine, sh9ks, ibrahimalkaser, Vnyarko2077, oanikeh, nolancrees and admin. Volume totals in sources.json have a broader scope. Each region in layers.json links to the scan and individual GeoTIFF. The session with the highest successful ID per region provides the 2,237 points in controls.geojson. Each point pairs longitude and latitude with pixels in its own region. Match by layer ID. Join masks.geojson to layers.json by slug.

## What the records show

443 regions used first order affine transforms. Six used thin plate splines (volume 1 pages 92, 97, 98, 101 and 503, plus volume 4 page 427 part 2). Four points was the most common count. The downloaded session point notes were empty, so the types of landmarks chosen cannot be inferred reliably.

Run python3 score.py with NumPy installed from this directory. For each eligible region fit an affine transform with each point left out in turn. Measure the prediction error for the withheld point in approximate local ground feet. The median of the 392 region medians was 16.3 feet. The 51 three point regions and six spline regions have blank scores. Weak point geometry may inflate errors. A shared offset can leave a low score. This is an internal check, not a survey of absolute accuracy.

## Using the imagery with 1901

crosswalk.csv lists 1957 masks covering at least 1% individually of each original 1901 placement in the lab SHEETS array (commit 249983d). 218 of 260 placements have a candidate. Empty rows indicate no qualifying overlap. Values describe estimated coverage, not alignment confidence. Masks may overlap. These footprints use the original three corners and optional crop polygon, excluding review overrides and additional insets. Run python3 crosswalk.py with Shapely 2 installed to recompute against review.html. For Sheet 47 check volume 1a pages 73a and 75a first. For 48 start with 75a, for 49 start with 78a.

First compare 1957 buildings and alleys with the 1930s and 1960s aerials. Then identify unchanged corners on 1901 and check lot widths against parcel boundaries and surviving houses. Keep some landmarks independent of fitting. Check small structures and seams manually. Never copy pixel transforms between years or infer a building date from a shared outline.

## Offline recovery

sources.json lists the original mosaic URLs, file sizes, SHA256 values and contributor counts. tiles.json records the service templates and bounds. Both sites load only tiles in view from the external service. If URLs change, verify new coverage before replacing them. The five source GeoTIFFs are archived separately from Git. Volumes 1a, 2, 3 and 4 open directly in QGIS. To reassemble volume 1 on macOS in a directory with the four parts and no existing destination file, run

    cat DSM1957-Vol1.tif.part{0,1,2,3} > DSM1957-Vol1.tif
    shasum -a 256 DSM1957-Vol*.tif

Compare the hashes against sources.json. Use a windowed raster reader at full resolution.
