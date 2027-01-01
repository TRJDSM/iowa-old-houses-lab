# Small Street comparison with the 1957 mosaic

Starting research head `658fb89cddec964436bd20b1cb4a75415e3033f0`. Keep the [existing paired trial](../20261231-west-pair/README.md) unchanged for further research. Both placements remain deferred. The proposed 8.5 m southward translation is rejected. No map changes or approvals.

The owner packet contained an empty sources manifest and a GIS error object for each of the 1930s and 1950s requests. Its status did not retain the server's detailed reason. Iowa State's separate map download returned HTTP 400 here. The main viewer's 1950s Polk County backup loaded but was too coarse to isolate these boundaries. No aerial was used to derive a control.

## Observations

The [main map](https://trjdsm.github.io/iowa-old-houses/) displayed the 1957 Sanborn layer from OldInsuranceMaps contributors and Library of Congress Sanborn coverage through 1957. We compared the printed boundary returns at corresponding corners with modern labels and pins hidden. The historical mosaic is itself georeferenced, with uncertain registration and possible changes between editions. These are exploratory discrepancies with that mosaic, not measurements of absolute ground error. No point from it was used to fit either sheet.

| Sheet | Trial confidence | Observations | Original → paired RMSE | Small St RMSE | Lyon and Des Moines streets RMSE |
| --- | --- | ---: | ---: | ---: | ---: |
| 182 | Moderate-low | 21 | 16.10 → 5.16 m | 9.22 m (4) | 2.25 m (13) |
| 183 | Moderate | 19 | 11.04 → 3.89 m | 8.17 m (2) | 2.32 m (11) |

All sampled separations decreased. Nine locations repeat across sheets, giving 31 distinct corners. Many are from the same blocks. At Small Street the trials fall roughly 7 to 10 m north at Pennsylvania and E 9th. The north offset also appears on the west side of Maple. It is inconsistent across the rest of the area. A uniform 8.5 m shift south reduces Small Street RMSE to 1.64 and 1.57 m but raises the southern group to 8.81 and 10.25 m respectively. Sheet 183's eleven existing held parcel checks worsen from 0.87 to 9.19 m. The visual reference alone cannot distinguish 1901 drawing error, a later change to the street or a 1957 registration issue.

## Replay and limitations

[Corner observations](corners.csv) use top-left image pixels on the 2400 × 2827 sheet previews and CSS pixels on two 1363 × 936 views of the same 1957 layer at full opacity. The WebMercatorQuad tile 18/62909/97708 was displayed at 256 CSS pixels with top-left (553,484) in the north view and (454,232) in the south view. This gives roughly 0.45 ground metres per display pixel. Picks are approximate and 1–3 pixels of ambiguity alone can represent around a metre. Printed score precision is for reproducibility. See the [1957 source documentation](../../../data/1957/README.md). Private images are excluded.

Run `~/oih-env/bin/python -B docs/runs/20261231-west-1957/replay.py` for the fixed comparison and translation check. Next prioritize independent lot dimensions or a dated plat for the Small to Maple blocks, including both sides of E 9th. Check whether the historic right of way changed. Verify the Lyon hydrant and outward joins and inspect both renderers before public release. Do not repeat the failed aerial requests unchanged or distort the entire pair to fit one street.
