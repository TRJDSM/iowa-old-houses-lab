# What the verification permits us to claim

Assessment after [verification](runs/20261218T0326Z-verification/README.md) at 136229531164053ec921074b758ccc5cc9ebe4ca. Apply with [METHOD](METHOD.md). Proposals below confer no run authority. The verification README's local-only status describes capture time. Its original 20 files are preserved. Map excerpts come from [Sanborn Map Company, Des Moines, 1901, vol. 1](https://www.loc.gov/item/sanborn02629_003/), public domain. Credit Library of Congress, Geography and Map Division, Sanborn Maps Collection. Leaflet assets remain external.

## One record per reference and dependency

Record ID, producer, observation date versus publication date, object and physical side, source version/hash, units, CRS/datum/epoch, parent IDs, derivation, registration targets and adjustment method. Cite the metadata or mark unknown. Give each control three grouping keys and mark each relationship independent, shared or unresolved.

| Independence | What could couple observations | Challenge |
|---|---|---|
| Geometric | Opposite corners of one digitized polygon, collinear picks, repeated symbols on one line | Remove the entire object or street. Check rank, directions and leverage elsewhere. |
| Historical | A later atlas copied the earlier drawing, or the same ambiguous street dedication informed both maps | Seek a dated independent observation, original plat or recorded change. Verify continuity to 1901. |
| Registration | Parcel exports and assessor pins derive from one fabric, or different flights were rectified to the same mosaic | Trace upstream control, including manual snapping. Compare against independently positioned stable features. |

These are possible dependencies. [Iowa State](https://ortho.gis.iastate.edu/) dates its 1930s photographs to 1936–41. Different acquisition years alone establish neither registration independence nor 1901 continuity. Assign unresolved shared origins one influence budget for sensitivity testing. A common CRS alone does not imply shared error.

Compare signed offsets on stable features **between references before using Sanborn**. Repeat with each lineage removed, including descendants. Report common shifts and disagreements by district. Two disagreeing frames cannot identify which is correct. For observed displacement d = sheet correction + reference bias, adding a constant vector to one term and subtracting it from the other changes no residual. If no independently bounded geographic tie survives, absolute translation is unidentified. Report relative geometry and withhold an absolute correction even if all fits agree.

## Internal geometry first

Use original scan pixels. Record endpoints, visible annotations, units, confidence and alternative interpretations before consulting modern overlays. Compare repeated picks and line widths with dimension discrepancies.

| Evidence | Constraint and limit |
|---|---|
| Scale bar, explicit building lengths | Local pixels per foot along the observed direction. Confirm the annotation denotes length and belongs to this panel. A single bar cannot diagnose both axes. |
| Street and alley widths, frontage chains, block totals | Check opposite right-of-way lines, spacing and sequence. Sum frontages and intervening alleys once, compare with an independently stated total and reverse the traversal. Repeated totals copied from the same arithmetic are dependent. |
| Subdivision bearings, nonparallel dimension chains, block diagonals | Test internal angles, anisotropy and shear. Compare parallel axes across the sheet. Rotation needs a credible external bearing with known basis and grid convergence, or separated external points. |
| Identified monument or surviving corner with independent coordinates | One point fixes translation only with orientation and scale fixed. Additional distributed ties must test both and challenge identity. |

Distinguish record versus measured dimensions, slope versus horizontal distance, survey units and bearing basis. Test for widening, vacation, lot splits and rebuilt walls. Ink offsets, schematic symbols, exaggerated narrow spaces, local inset scales, folds and scan deformation can mimic stretch. A single raster rarely identifies the physical cause. Do not force dimension closure or infer position from dimensions alone.

## Audit support before claiming accuracy

V1's [generator](../experiments/verification/benchmark.py) gives true translation and shared bias the same observable distribution. No robust estimator using only those arrays can reliably separate them. Sparse or clustered evidence was detectable. Rival lot matches and bowed residual patterns may be detectable with repeated structure or cross-block checks. An unobserved edge can bend without changing any input.

**Retrospective diagnostic, not validation.** Recreated the frozen input digest using the recorded seed through the generator's shuffle, without refitting. For each trial use only original XY and the known 960 × 1200 ft test domain. Flag if any side's outer eighth lacks a point (x beyond ±360, y beyond ±450, tested separately). Join flags to decisions and labels afterward.

- Pooling fit and selection locations flagged all 20 decided unseen-edge cases, 5/117 decided translation, rotation, scale, combined and affine cases, and only 1/22 shared-bias moves.
- Selection locations alone flagged 76/117 of those standard cases. Presence of a fit point is not independent verification. This exploratory rule depends on a known footprint, which the v1 child did not explicitly receive. Never use the observed counts as a tuned acceptance rule.

Map the actual footprint by block and edge segment. Record nearest **independent** distance, angular spread, gaps, perpendicular versus along-line support and influence of distant points. Compare every proposal with original on the same retained checks, including previously good blocks. Plot signed vectors, worst regression and changes under competing models and deletion of a point, block, street and lineage. Large changes warrant deferral. Stable answers can still share bias. Mask unsupported claims locally. If a single global transform could harm a reliable area, withhold the placement until resolved.

Use ≤2, >2–5, >5–10, >10–20 and >20 international feet as **observed radial error bins** at identified checks. Retain exact values and separate normal-only errors. Report modeled uncertainty separately with assumptions, sensitivity and common errors that remain unbounded. Claim demonstrated local performance only for comparable independent final checks with count, spatial extent, reference quality and tail errors. Sparse samples cannot establish a reliable p95. Unknown applies even at a zero residual when ancestry or coverage fails. Two feet is an aspiration until picking, drafting and reference errors jointly support it. Test whether plausible errors cross the actual property boundary even inside the best bin.

## Protect information separately from position

Inventory vulnerable marks from the full scan and crop, including small sheds, line ends, alleys, addresses and labels. Compare static polygon, stored PBX, freshly recomputed PBX, isolated pixels and composite. Include thin lines and glyph extents, not just centroids. Record clipped fractions, broken connectivity, legibility and double ink. Require the same dated physical object, geometry, attributes and readable context on an independently inspected neighbor in the combined view before calling a loss replaced. Otherwise mark unresolved and retain source access.

- No automatic trim is a useful diagnostic upper bound on retained ink. It exposes borders, duplicate labels and overlap clutter.
- Fixed high-resolution PBX per scan/crop removes load-order variation cheaply but can freeze a bad cut. V1 showed both starts cut the May building.
- Prefer testing conservative precomputed boundaries keyed to source hash, crop, part and version. Protect meaningful strokes with a buffer for sampling uncertainty. Inspect overlap ownership and exceptions manually. Precompute offline to limit runtime cost. Complex paths add draw cost and require invalidation when sources change. A wrong static mask still needs separate review.

## Next tests, in priority order

1. Use the cached May and 13th witnesses for a small isolated comparison of the three clipping options, holding placements and response bytes fixed. Require history-invariant coverage, readable protected marks, explicit duplicate review and a draw-time comparison. Test both desktop and mobile before any viewer proposal.
2. Independently document 63/73 reference ancestry and test Clark identities and frontage closure on originals. Resolve side and sequence before refining picks. Reserve fresh geographic checks. This work need not wait for rendering repair. Require both lines of evidence before recommending publication.
3. Before trusting automated selection, run a **new** small paired challenge. Freeze v1 unchanged. Its shuffled child had no explicit answer channel, but family-specific sampling, fixed outlier row order, shared design knowledge, selection reuse and a now-public seed limit generalization. Paired noise ignored by point scoring, exact source coordinates and uniformly spaced scoring also simplify reality.
4. Use eight fresh layouts per pair type. Pair true shifts with biased unchanged cases having identical primary observations. Pair smooth and bent sheets identical on sampled interiors. Add matched unchanged and simple-correction controls. Shuffle rows, vary edge direction, noise on both sides and error clustering. Supply footprints and provenance to safeguards. Compare v1, spatial warnings alone and lineage checks plus spatial warnings on the same primary records. Then reveal a small independent registration or perimeter check to each method as a separate evidence condition, reserving other blocks for final scoring. Keep ambiguous twins together until predictions freeze. Separate gains from new data versus new rules. Report paired false moves, missed valid gains, deferrals, unsupported claims, area left unknown and worst boundary loss. A method that abstains everywhere fails the utility test. Treat this as a pilot, not calibration.
