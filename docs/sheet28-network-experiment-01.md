# Regional experiment 01 — rejected for release

Baseline: original commit 0366f582ad87092a253ca61d00f490e9d886ed3f.
Inputs: data/controls/sheet28-relative-ties.json (16 approximate pairs), data/controls/sheet28-candidates.json (six unverified absolute comparisons, all on 28).
Fit: EPSG:3857 baseline interpolation then conversion to EPSG:26915 metres. Sheets 28 and 40 fixed, 11, 12, 25, 26, 27 adjustable. Test translation-only and similarity corrections with robust soft-L1 least squares, tie scale 3 m, baseline regularization at center and 4 corners (15 m scale divided by sqrt(5)). Ten fit pairs, six withheld pairs. Similarity parameters describe a displacement at sheet center plus a complex scale/rotation correction around it. No absolute candidates used for fitting.

| Model | Fit RMSE (ft) | Held-out RMSE (ft) | Worst held-out regression (ft) |
|---|---:|---:|---:|
| Baseline | 88.5 | 62.7 | 0 |
| Translation | 8.6 | 48.8 | 59.8 |
| Similarity | 3.4 | 38.7 | 36.5 |

Held-out detail:
| Pair | Baseline (ft) | Translation (ft) | Similarity (ft) |
|---|---:|---:|---:|
| 9th/Pleasant 26/28 | 136.5 | 10.4 | 10.3 |
| 9th/Center 25/27 | 42.2 | 19.0 | 12.9 |
| 10th/Center 25/40 | 14.9 | 74.7 | 51.4 |
| Oak/Center 25/40 | 17.4 | 72.2 | 49.7 |
| 10th/High 26/11 | 31.7 | 32.7 | 50.0 |
| 10th/Grand 26/11 | 41.1 | 44.3 | 33.0 |

No candidate deployed. Do not infer absolute accuracy from seam RMSE. Some withheld pairs are correlated with fitting observations; no independent final validation set. The assumption that 28 and 40 are fixed is only provisional. Strong movement of 26 (125 ft at center in similarity fit) requires independent geographic evidence. Next: establish verified geographic control on 25/26/27/11/40, with special attention to 9th/Pleasant, and distinguish changes in right-of-way geometry from registration errors. The 1930s/1950s imagery is useful for continuity but not sufficient alone to prove two-foot precision. Preserve the production and lab baselines.
