# Current handoff — Des Moines 1901 lab

Updated 2026-12-20. This is the single living entry point for ChatGPT, Codex, Claude and any successor. Read [AGENTS.md](../AGENTS.md) first. This file is context, not authorization to start a run, change billing, install software or publish. Follow Tyler's current instructions. Do not auto-resume. The authoritative current research checkpoint is the verified remote head of `research/second-run-preparation`, not a SHA in an old report.

## Goal and state

Complete the 1901 Des Moines Sanborn overlay with defensible property-level accuracy, historically correct joins and preserved small features. 260 placement entries across 184 scans; tracker as of this handoff: 15 approved (including 47 and linked 65a/65c), 40 retained original, 103 deferred, 5 rejected, 97 unexamined. Never self-approve or move a protected placement. The live tracker and approval lock are authoritative; counts here are a snapshot. Existing sound originals may remain. No geography changed during historical reference or index integration.

- [Lab repository](https://github.com/TRJDSM/iowa-old-houses-lab), research branch `research/second-run-preparation`.
- [Published laboratory](https://trjdsm.github.io/iowa-old-houses-lab/review.html): lab main at `ccd3e0a33d49274fb8d3922c38a1bdbd12c616a2` when this handoff was written. Select Revised 1901 for review.
- [Main map](https://trjdsm.github.io/iowa-old-houses/): separate repo, `c6b22d9f0c534aa851fb26ae27ee1849c4871e71` at this handoff. Do not edit it under lab-only authorization.
- Prior verified reference integration `1f4a812a4f73edd31e789314f7256fadb2f8d28b`; Mac local commit `40bd57a` was reported as the identical tree with different history. Preserve both histories; never force, reset, clean or overwrite dirty work.

## Start on the Mac (or read-only review elsewhere)

2017 Intel MacBook Pro, 8 GB RAM, Ventura. Repository `~/iowa-old-houses-lab`, Python `~/oih-env/bin/python`, original ZIPs `~/oih-data/archives`, reference files `~/oih-data/reference`, cache `~/oih-cache`, reports `~/oih-results`. [Workstation and disk guards](WORKSTATION.md); [run policy](AUTONOMOUS-RUN.md); [method](METHOD.md); [reliability](RELIABILITY.md). Use existing dependencies; no full raster downloads or new services without permission. Original archives and private imagery stay outside Git. Verify local status, worktrees and remote heads, preserve local commits and reconcile different IDs with actual tree comparisons. If no Mac access, state that local execution is unavailable.

```sh
cd ~/iowa-old-houses-lab
git status -sb
git worktree list
git rev-parse HEAD
git ls-remote origin refs/heads/research/second-run-preparation refs/heads/main
export PROJ_NETWORK=OFF
~/oih-env/bin/python -B scripts/pipeline.py audit
~/oih-env/bin/python -B scripts/pipeline.py status
```

Use [pipeline guide](PIPELINE.md) for exact syntax: inspect, evidence, clip, screen, translate, align, geo, seam, evaluate, joint, joint-fit, reference and batch. Standalone feature_clip.py, complement_clip.py and render_coverage.py cover clipping and bounded render replay. Run repetitive work offline with AI closed. For a new batch output directory use `pipeline.py batch --output ~/oih-results/<new-name>`; resume only a matching manifest. Key by complete LOC ID plus exact part; for unsplit keys the final colon is significant.

## Latest completed work and verification

The Mac research worktree reconciled starting remote checkpoint `a9cd1981c0c34fbcf5107da6cd11b7b4e78cedec` with local history in `3eafe0c941dd1cbad5c4064da5d94480e63c0bd0`. The reconciliation tree exactly matches the starting remote. All 116 Python regressions, Node renderer and viewer checks, archive and disk audit, 77 historical file hashes and dependency check passed. The 4200 × 3897 index WebP decoded. A Node check exercised layer selection, recentering, opacity and removal with map stubs. Live index rendering was outside that check. Geometry and all 15 approvals were preserved. [Prior reference integration and batch results](runs/20261220T130847Z-historical-reference/README.md)

- [1891](../data/1891/WORKFLOW.md) and [1957](../data/1957/WORKFLOW.md): 517 regions, 2,555 imported controls; ordinary static coverage 109 both editions, 109 1957 only, 42 neither. These are search leads, not independent certified controls. All 102 deferred placements have a 1957 lead. Missing scores, spatial support, changes over time, shared reference lineage and source mosaic differences matter. Mosaics are optional Library recoveries, not required for metadata queries.
- [1901 key maps](../data/key1901/README.md) now merged from lab main. Approximate original index registration, 45 modern intersections and 71 checked labels; volume median withheld intersections 24/29 m and median label-to-current-sheet-center 33/48 m. Use for candidate locations and adjacency, not property boundaries or placement approval. Index overlay already published; do not rerun its downloading builder unnecessarily. No index CLI extension required at this stage.

## Owner review workflow · December 20, 2026

Tyler explicitly directed that pending placements judged suitable for his preliminary inspection be available in the **main project** under 1901 Revised, not just the laboratory. Preserve his original 1901 Sanborn/Full Map geometry; do not use it as a place to publish adjustments. The preliminary review list is not approval or a claim of certified accuracy; do not relax final geographic and renderer verification or modify protected placements. Prioritize reviewable placements rather than accumulating research-only reports. No new run is authorized by this handoff.

Main project `TRJDSM/iowa-old-houses` main commit `b975c24f4e5ee82e33266d3e746fc6eb93963ce6` adds a separate native **1901 Revised** overlay to [the main map](https://trjdsm.github.io/iowa-old-houses/). Only index.html changed. It copies the 15 approved geometries from lab main, including the linked Sheet 65 inset and Sheet 47 mask exceptions, and adds seven unchanged provisional review entries (43, 76, 79, 158, 214, 215, 216) with explicit pending human review status. Their known geographic and coverage limitations remain in the prior publication review below. These seven are pending *preliminary* review in the main map, not the lab tracker's formal validated candidate_pending_review status; their existing research statuses remain retained_original. No new approvals, anchor moves or lab viewer changes. The main map's original SHEETS array is byte-identical, and the separate layer uses the existing identical SCV renderer. All 23 inline scripts parsed, a data-level smoke test verified 22 placements, 15 approved, 7 provisional, linked 65 and 47 exceptions, and remote HTML readback matched exactly. Live Pages deployment subsequently verified in Chrome: the overlay selector includes 1901 Revised, selecting it works, searching Sheet 43 recenters with the red sheet boundary and the LOC historic raster and modern imagery visibly load. This is a deployment and single-sheet smoke check, not comprehensive join/coverage validation. Future authorized publication should update the main Revised layer using full source keys, with explicit pending/approved metadata, and record each review list in the handoff; preserve original map and pin data. Reconcile the Mac's production checkout before editing. The main site is the owner's review destination going forward.

## Candidate publication review · 2026-12-20

Reviewed saved evidence from verified research head `c08b5da0e6ffbe6c0781fc356d86b5c47ba1d229` and the identical local tree at `2d1b953ef6e8577f139eeb4add126b550b2b9931`. No candidates qualified for publication. Counts remain 15 approved, zero pending, 40 retained original, 103 deferred, 5 rejected and 97 unexamined. Lab main remains `ccd3e0a33d49274fb8d3922c38a1bdbd12c616a2`. The served viewer matched its `review.html` blob. The Node integrity check passed and the historical verifier checked 77 file hashes. This checkpoint changes only the handoff. There was no new browser run, source acquisition or local evidence.

- **43, 76, 79 and 158.** Saved measurements supported retention within picking uncertainty. The Spring Creek edge on 79 and the join with 159 on 158 remain open. The screening records lack the required actual-renderer checks with all visible neighbors. [43 controls](../data/controls/university-screen-01.json), [76/79 controls](../data/controls/north-screen-01.json), [158 controls](../data/controls/east-screen-01.json)
- **214, 215 and 216.** The Phase 8 measurements support retaining the originals. The absolute parcel checks share a cadastral lineage, east 215 lot correspondence is unresolved, and small-feature coverage and runtime clipping remain unverified. [214/215 report](runs/20261221T021337Z-sheets-214-215-8d/README.md), [216 report](runs/20261221T030117Z-sheets-216-217-8e/README.md)

If separately authorized, start with the existing 214–216 measurements and verify the unchanged placements and all visible neighbors under the [mandatory renderer check](METHOD.md#mandatory-candidate-publication-check). Stop on a demonstrated coverage defect or unresolved join.

## Phase 8E decision

Phase 8E started from verified research remote `27b9d40de39ff646d3cdae73bd980b31ffcfc0e0` and identical local tree at `921a92a0fa41112aa94b0f36524481f518dd647b`. Sheet 216 is a measured retained original. Its 0.73 m translation worsened the held E 29th/Dean RMSE from 0.43 to 0.46 m and traded Walnut for Logan against fixed 215. Sheet 217 is deferred at baseline. Same-side E 30th returns differ by 5–11 m and the east Fairgrounds overlap also disagrees with fixed 218. Five west-side returns on 217 fall outside its static mask. Its interior lacks distributed independent absolute controls. No anchors, masks or approvals changed. [Phase 8E report and evidence](runs/20261221T030117Z-sheets-216-217-8e/README.md)

All 116 Python tests, viewer and renderer checks, 77 historical hashes, dependency check and offline audit passed. Two offline replays were byte-identical. Phase 8D's cached 216 derivative and west seam evidence were reused. The eastern 1930s JPEG and parcel slice are in the lab cache. The modern window timed out, and the remaining source excerpts and acquisition reports are local under `/tmp/oih-20261221T030117Z-sheets-216-217-8e`. No new browser run. Fairgrounds-side property correspondence and the coverage of small structures remain unresolved.

For the next authorized cluster, consider unexamined 219a and 220. Their ordinary footprints both have overlapping 1891 and 1957 leads. Screen for stable blocks away from changed rail and facility boundaries before committing to a fit. Preserve 217/218 as a relative witness pair until independently located historical Fairgrounds controls become available.

## Phase 8D decision

Phase 8D started from verified research remote `7802840a14b2a9b636160fb3755a649285a62c0f` and identical local tree at `53a7509fff1a6477588dedd1db0c92976911afe6`. Sheets 214 and 215 are now measured retained originals. The translations changed held parcel RMSE from 2.89 to 2.74 m on 214 and from 2.52 to 2.66 m on 215. The 214 trial worsens Dean by up to 1.34 m, and the 215 trial worsens outward Logan and Dean frontage matches against fixed 216. The tracker records both dispositions. Viewer geometry, baseline, all protected placements and approvals remain fixed. [Phase 8D report and evidence](runs/20261221T021337Z-sheets-214-215-8d/README.md)

All 116 Python tests, renderer and viewer checks, 77 historical hashes, dependency check and pipeline audit passed. Two numerical replays were byte-identical. Browser coverage was outside the run. Bounded 1930s and 2023–25 aerials and 272 public parcel geometries remain in the Mac cache, with scratch crops and acquisition metadata under `/tmp/oih-20261221T021337Z-sheets-214-215-8d`. The geographic checks share one cadastral source. The exact east 215 lot-to-lot assignment is unresolved.

For a later authorized cluster, examine previously unexamined 216 and 217 eastward. Start with the unchanged 215 outward witness, and use the metadata for 1957 volume 2 pages 186 and 237 to find street and frontage evidence before selecting new fit and holdout groups. Verify street changes on both sides of E 29th and keep the Fairgrounds-side land outside a fit if it lacks stable controls.

## Phase 8C decision

Sheet 67 remains deferred at baseline. The Phase 8C report, frozen picks, replay and machine-readable results are in [the Sheet 67 run directory](runs/20261221T015500Z-sheet-67-8c/README.md). Same-side 8th Street picks reduce the withdrawn trial's relative errors against 66 from 11–23 ft to 2–5 ft. The wider apparent offset had included the width of 8th Street. The trial still leaves 16–17 ft at the duplicated University buildings and alley against locked 49. Locked 65a adjoins 66 in the static footprints. No direct 65/67 join was found. Two offline numerical replays were byte-identical. Safari reached 11 of 18 states in the archived two-trial seam replay. Its completed desktop comparisons preserve the inspected shed with the saved mask allowance. Live coverage at the current anchors remains unverified.

This checkpoint adds evidence and updates this handoff. It leaves the published viewer and tracker unchanged, with 15 approved, zero pending, 37 retained original, 102 deferred, 5 rejected and 101 unexamined. Local extracts and reference reports are temporary under `/tmp/oih-20261221T015500Z-sheet-67-8c`. Safari artifacts are in its temporary `oih-6c-49-67-4gomyv89` directory. The report records the verified cache source, exact limits and output digest.

For a later authorized investigation, inspect bounded 1957 volume 1a page 77a (66000) at the University shed and alley, and volume 3 page 314 [2] (29792) at 8th and Indiana/North. Use page 316 (29794) to look for a separate check around 5th/Indiana. Establish feature continuity and independent geographic support before fitting. The 1957 evidence in this checkpoint is static mask and registration metadata. The cached 1950 aerial did not resolve the shed or historical property sides. [Earlier University trials](runs/university-overlap/README.md)

Other preserved investigations: [Phase 8A 175/176](runs/20261220T065623Z-sheets-175-176-8a/README.md) (175 original, 176 deferred); [Phase 8B 156/165/166](runs/20261220T120248Z-sheets-156-165-166-8b/README.md) (156 original, 165/166 deferred). Do not repeat without new evidence. Focus on placing maps, not speculative tool development.

## Required checkpoint handoff

Before every substantive authorized research commit/push, update this file in the same checkpoint: date, starting verified revision, changed files and decisions, latest counts, evidence/report links, test results actually observed (or not run), local-only data locations, unresolved limitations and a concrete next proposed task. Distinguish research from published viewer state and human approvals. Use the actual remote head after publication in the closeout message rather than trying to embed a commit's own hash in its contents. If interruption or quota prevents publishing, save local progress and explicitly report what remains local. No handoff grants future authority. Keep this briefing concise; link detailed reports, preserve prior versions through Git. One agent writes at a time; alternate providers rather than running duplicate AI reviews. No extra AI services or paid API coordinator.
