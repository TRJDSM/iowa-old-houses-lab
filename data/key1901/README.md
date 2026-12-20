# 1901 Index · Approx.

Use the colored areas to identify likely sheet numbers. Select a detailed map and add the index as a second layer to compare. Zoom out to see adjoining sheets. The printed number can be offset from the center. These locations do not establish building footprints or lot boundaries.

The two Library of Congress Sanborn key maps are [Volume 1](https://www.loc.gov/item/sanborn02629_003/) and [Volume 2](https://www.loc.gov/item/sanborn02629_004/), image 0000 in each. This is our own approximate registration. No third party 1901 placement was available from OldInsuranceMaps at the time of import.

The control file contains manually identified street intersections on the scans scaled to 1200 pixels wide, with longitude and latitude from [Des Moines street centerlines](https://services.arcgis.com/HT7H9QGiZQoRJDpJ/arcgis/rest/services/Street_Centerlines_view/FeatureServer/0). Multiple matched intersection nodes were averaged. Some streets have moved. Each scan gets a separate robust affine fit in Web Mercator. The cut polygons suppress margins. Volume 1 has priority where the masks overlap. Peripheral insets and areas outside the control network are especially uncertain. Consult originals for marginal text and missing detail.

| Volume | Intersections | Median held out intersection difference | Printed numbers checked | Median distance to existing sheet center | Largest distance in sample |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 27 | 24 m | 32 | 33 m | 66 m |
| 2 | 18 | 29 m | 39 | 48 m | 207 m |

The intersection check omits each point in turn. The separate sheet comparison uses numbered labels and full image centers from the lab SHEETS array. Several fits were explored using these comparisons, so this is a diagnostic sample. Existing sheets may have errors of their own. No existing sheet coordinate entered the affine solves.

Run python3 build.py in this directory with Pillow and NumPy. It downloads the two 3000 pixel wide scans if absent. The checks file gives sheet number and label pixel coordinates. Keep the generated preview and downloaded scans local. Publish the same index1901.webp in both viewers and synchronize the printed bounds if the geometry changes.