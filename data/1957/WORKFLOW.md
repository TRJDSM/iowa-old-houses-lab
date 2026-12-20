# 1957 reference integration for the 1901 lab

Research preparation: 2026-12-20. Source publication [a4f76bd](https://github.com/TRJDSM/iowa-old-houses-lab/commit/a4f76bd98143cbf67ae76fb27ae5207c5bd110da). This is a metadata review, not new geographic measurement or approval.

## Combined reference inventory

Joined the saved 1957 crosswalk (984 rows, 260 distinct sheet/part pairs) to all 260 exact tracker keys, checking that sheet/part is unique in this edition. Joined the archived 1891 coverage lookup by exact key. The snapshots use different overlap cutoffs: 1891 positive union area, 1957 at least 1% from an individual mask. Both use ordinary placement footprints from the older viewer snapshot; recompute for current geometry and display variants.

- Both editions: 109 placements; 1957 only: 109; 1891 only: 0; neither: 42.
- Of 218 1957 candidates, 175 have an individual region covering at least half the footprint and 28 at least 90%. Do not sum individual shares to estimate union area.
- All 102 deferred and all 37 retained-original entries have 1957 candidates; 59 of 101 unexamined do. No implication of geographic quality.
- 216 of 218 have at least one scored candidate. 48 have at least one three-control candidate.
- 449 unique source region IDs, 449 polygon masks, 443 affine and 6 TPS regions. The 2,237 imported control notes are empty. The 392 scored regions include 38 with median withheld error above 50 ft, 11 above 100 ft. Volume 3 page 386 [2] (30357) has a maximum of 8,331.99 ft; this is an extrapolation/consistency warning, not measured ground error. Four-control scores can be highly unstable.

## Existing investigations: initial search leads only

|1901 sheet|1957 candidate|Individual overlap|Median/max withheld ft|
|---|---|---:|---:|
|48|1a page 75a|49.48%|42.37 / 52.62|
|49|1a page 78a|43.21%|21.05 / 30.26|
|66|3 page 314 [2]|39.38%|6.83 / 12.06|
|67|3 page 316|45.07%|11.06 / 13.80|
|156|2 page 158|74.92%|9.25 / 16.00|
|165|2 page 174|58.49%|16.23 / 26.76|
|166|2 page 174|59.17%|16.23 / 26.76|
|175|2 page 194|61.45%|5.70 / 10.89|
|176|2 page 197|87.85%|11.10 / 18.02|

No 1891 mask covers 48, 49, 66, 67, 175 or 176 in the saved lookup. The 1957 reference is a new search opportunity for the unresolved investigations. Verify exact feature location and survival independently. Later maps incorporate revisions over time, not a single 1957 observation date. Hosted raster mosaics date to December 2025 and may not match selected later layer/session metadata. Shared registration sources or contributors cannot be treated as independent controls.

## Local integration

Use scripts/reference_1891.py, data/1957/crosswalk.py and score.py as reference implementations, not as unchecked in-place writers. Both 1957 scripts write committed CSV filenames; reproduce in temporary directories only. Generalize the existing read-only footprint lookup into a year-aware adapter; join digitized controls and validation by stable layer ID, masks by unique slug, sessions by exact ID and volume. Preserve missing scores as unknown; distinguish three-control fits, TPS, weak/ill-conditioned and outlier-prone fits. Keep source dates, hashes, source links, exact placement keys, geometric coverage and historical confidence separate. Calculate union coverage, preserve per region shares and separate Full Map vs Revised display overrides. Index static footprints once for the collection; avoid opening raster payloads or downloading anything. Keep historical CSV snapshots immutable and generated reports outside Git. Run existing integrity tests and focused fixtures on local Mac before use. No new geographic candidate or approval.
