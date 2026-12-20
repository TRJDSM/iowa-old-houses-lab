# Phase 6A · Feature clipping

Input checkpoint 0f4bb66e22a6ef02e1953717e5a899689155d894. Offline replay
of existing evidence. The [verification report](../20261218T0326Z-verification/README.md)
supplies the box and two probes. The [Safari record](../20261218T0326Z-verification/safari.json)
has SHA-256 d1c8babd8d9e9c8c0388b21e94c14d456dcf4af962547201ec333a1233670f11.
Use the stored PBX rectangle and compare opposite first zooms at matching
viewport, DPR, zoom and delivered image digest. The diagnostic checks the
recorded viewer's crop and ordinary mask against those in the current viewer
verified by Node. Geometry is expressed in unrotated full-source UV.

| Supplied geometry | Static mask | Recorded PBX |
| --- | --- | --- |
| 73 May building proxy box | Fully retained | Partly clipped in all 18 states. Desktop DPR 1 retains 27.6% of the box. Effective DPR 2 retains 15.7% after a low start and 63.3% after a high start. |
| 73 May probe (.028, .202) | Included | Excluded after a low start and included after a high start at effective DPR 2. Excluded at desktop DPR 1. The archive corroborates the effective DPR 2 change at zoom 15. |
| 63 13th Street probe (.15, .018) | Included | At desktop DPR 1, included after a low start and excluded after a high start. The archive corroborates that change at zoom 18. Included for both starts at effective DPR 2. |

The May percentages describe a conservative box. The saved evidence supports
partial clipping of the building, with its exact retained area unknown. The
13th Street observation is a point sample with unknown line extent. PBX
inclusion is geometric even for points outside the recorded viewport.
Preservation by a neighbor remains unknown for both features.

Discovery index — Identical crop and static mask retain the supplied geometry.
Opposite first loads reproduce different PBX exclusions on known historical
marks. The result is scoped to the recorded loads and supplied shapes.

Reproduce with [the offline commands](../../PIPELINE.md#historical-feature-clipping).
