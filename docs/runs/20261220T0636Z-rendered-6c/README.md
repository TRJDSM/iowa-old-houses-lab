# Phase 6C · Rendered historical coverage

Input checkpoint 17533837fc9433f0ce7d7670b3d849f0d3ba13e8. Offline
loopback Safari 18.6 and Leaflet 1.9.4 on the Intel workstation.
Use the [pipeline instructions](../../PIPELINE.md#rendered-historical-coverage)
to regenerate temporary contact sheets and full JSON. The compact
`observations.json` retains selected comparison states, the immutable source
digests, masks, measured counts and contact sheet digests. The source is
Sanborn Map Company, Des Moines, 1901, Library of Congress Geography and Map
Division. The contact sheets depict the isolated canvas and actual combined
buffer without a basemap.

## 63/73

The current-anchor preflight requested a 1900-wide Sheet 63 response absent
from cache. The completed run used the original anchors, ordinary static
masks and exact JPEGs from the archived replay. All six sequences completed
in 9.46 s. The recorded May box and 13th Street point come from the
[verification report](../20261218T0326Z-verification/README.md).

| Matched viewport and final zoom | Ordinary low → high start | Fixed conservative and untrimmed |
| --- | --- | --- |
| 73 May proxy, effective DPR 2 at z15 | 24 → 60 covered of 84 on-screen proxy pixels, May point alpha 0 → 255 | 84 of 84 covered, point alpha 255 on both starts |
| 63 13th Street, desktop DPR 1 at z18 | Point alpha 255 → 0 in isolated and combined renders | Point alpha 255 on both starts |

The matched ordinary coverage changes cover 1,082 backing pixels in the May
window and 3,065 in the 13th Street window. Fixed and untrimmed comparisons
have zero alpha changes in these matched windows. The fixed rectangles were
expanded to protect the documented probes. They are evaluated alternatives
for these specific failures. Box pixels include paper. The point samples
leave adjacent ink and complete building preservation unresolved.

## 49/67

All 18 states completed in 40.96 s with local derivatives of the verified
original JP2s. Both deliberate masks use the saved 49 similarity and 67 axis
transforms, with PBX disabled. At z20, desktop DPR 2, the 288,000-pixel window
recovered zero fully transparent gaps against the untrimmed reference in
either complementary variant. The exact split reduced opacity on 720 pixels
to a minimum of 216/255. The archived allowance restored all pixels to fully
opaque and increased overlapping isolated coverage from 720 to 2,160
pixels. Both starts agree at z20. The buffered variant still has up to 351 pixels
of reduced opacity in the wider z17 window. The archived JPEG replay found transparent
pixels at this seam. These local derivative results reproduce a different
manifestation of incomplete opacity.

The contact sheet shows doubled right-of-way and shed lines in the
untrimmed composite. In the complementary variants, the shed marking and
nearby small yellow marks survive in the selected 49 panel. The dark or
colored overlap proxy is 36,759 pixels untrimmed versus 1 exact and 5 with
allowance in this window. The mask tradeoff applies to this corridor,
geometry, source derivative and viewer sampling. It does not quantify
feature correspondence or establish an allowance for other routes.

## 47/65

All 18 states in the central case completed in 41.54 s with independently
verified original JP2 derivatives. The z20 desktop DPR 2 central and west
windows retain coverage on all 288,000 backing pixels in each window.
The central overlap falls from 288,000 to 3,823 pixels. The saved exception
reduces opacity on 113 central pixels to a minimum of 199/255. The west
window remains fully opaque.

The isolated central panels show blank apron removed alongside deliberate
loss of the printed scale and page number. A distinct circled annotation
and hydrant mark visible on isolated 47 disappear at the inspected center
while nearby marks from 65 survive. The two sets of ink have distinct
locations and cannot be counted as verified replacements. The west strip
keeps the repeated 12-foot alley label and visible yellow outbuildings while
removing doubled street-edge linework. These windows sample part of the
geometric margin difference. Geographic continuity, feature identity beyond
the documented repeated drawings, and losses elsewhere remain unresolved.

A second inset-centered case completed all 18 states in 36.77 s. At z20
and effective DPR 2 all six in-viewport archived probes had alpha 255 on
their assigned isolated layers, including four on the inset. The selected
window shows the page number removed while the compass and 16-foot label
remain. This confirms visible blank paper removal beside retained details
and intentional omission of an annotation. The combined window has no
transparent gaps against the reference and 386 pixels with reduced opacity.
The probe and contact-sheet evidence support local retention claims only.

The wider z17 desktop DPR 2 central window loses 21,869 covered pixels
under the saved exception. The local color heuristic labels 19,654 of
these paper-like, 1,733 ink-like and 482 unclassified. The inset window
loses 2,921 pixels including 2,791 flagged ink-like. These counts flag
unresolved margin locations in the wider view. They leave individual
marks outside the inspected contact sheets unidentified.

Discovery index — Stable geometry can still clip a historical proxy
depending on first load or render a partly transparent edge after exact
partition. Fixed protection resolves the two named probe failures in the
archive replay, while complementary masks preserve or remove different ink
within a geometrically covered composite.
