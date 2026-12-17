# Autonomous 1901 georeferencing trial

## Goal and authority
Tyler has requested an unattended trial. Publish defensible new experimental candidates to the 1901 Revised Only layer of the lab without individual advance approval. Human approval remains separate from publication. Do not modify TRJDSM/iowa-old-houses, its Pages site, any external pin-sync service, or any of the nine visually approved anchors. No credit purchases, billing changes, new paid services, or attempts to evade usage limits. Stop cleanly when available resources or execution limits are reached.

## Start here
- Repository: TRJDSM/iowa-old-houses-lab, main.
- Familiar review map: https://trjdsm.github.io/iowa-old-houses-lab/review.html
- Immutable baseline: data/baseline-1901.json (260 entries, 184 distinct source scans).
- Current anchors: const SHEETS in review.html. REVIEWED1901 determines isolated layer membership. Do not confuse sheet number with unique source ID and part.
- Master checkpoint: data/placement-tracker.json. Nine approved entries: 11,19,20,21,22,24,26a,27,28 (volume 1). Sheet 25 deferred.
- Read docs/METHOD.md and the actual control reports under data/controls before working. Trial A/Trial B and later visual-review files document previous decisions.
- Confirm read/write access to lab only, actual availability of local source scans, GIS references, and executable Python/geospatial tooling before changing any placement. The handoff is not a substitute for the source data. Prior chat files may not be visible in a separate execution environment.

## Data acquisition
Use the original LOC Sanborn scans, preferably from the downloaded JP2 archives (Des-Moines-Sanborn-1901-Part-01-of-03.zip through Part-03-of-03.zip). Existing conversation exports: oih-sheet28-study.json and oih-sherman-study.json. They contain georeferenced 1930s, 1950s and modern aerials and 2017 parcel geometry. Verify actual file availability rather than assuming it. Read the lab viewer's GIS export functions for service URLs, reference bounds, and metadata. Where permitted, retrieve geographic reference data independently in batches, record coverage, CRS and image resolution, and cache locally. Do not upload private files or raw aerials to the public repository merely for convenience. If a source cannot be retrieved, record the blocker and continue a different supported region. Do not fabricate controls.

## Execution loop
1. Re-read tracker, review.html and immutable baseline; verify key uniqueness, matching identities, counts and approved anchors. Reconcile tracker and published state after interrupted commits. Use actual source imagery and references.
2. Prioritize surviving residential grids and blocks with several widely distributed identifiable references; work outward from reliable areas. Defer demolished or distorted areas, including 25 until stronger controls exist.
3. Distinguish historical block/lot boundaries, full street right-of-way, modern pavement and changed parcels. Assessor pins are candidate evidence, not surveyed building corners. Confirm same-feature correspondence. Use projected coordinates and actual image extent; preserve masks and source IDs.
4. Screen original placement. Try translation first, then rigid rotation, then uniform scale only if independent geographically distributed evidence justifies it. Avoid affine/shear/local warping on this unattended trial; defer instead. Never distort a map simply to minimize residuals. Check outward seams and preserve accurate regions. Use original canvas renderer conventions and PBX clipping for verification.
5. Require separately held-out spatial blocks/features, measurable absolute improvement, no meaningful regression in supported controls or adjacent seams, and convincing visual comparison. A low fitting error or automated nearest-line score alone is insufficient. For retained originals, record validation but do not label them revised. Do not rely on 1884 or 1920 overlays as ground truth.
6. For each eligible candidate save a reproducible control report with original/revised anchors, actual observation coordinates and identities, source provenance, CRS, model, fit and holdout metrics, seam checks, uncertainty, excluded regions, and rationale. Save preview where feasible. Mark as candidate_pending_review, not approved. For a deferred/rejected sheet, record why and the next evidence needed.
7. Publish in small reversible batches to review.html only. Update both SHEETS anchor entries and REVIEWED1901 inclusion list (use full unique IDs/parts, not ambiguous printed numbers). Keep all 260 baseline entries and unrelated controls intact; preserve all nine approved anchors exactly. Syntax check every inline script, compare arrays and whitelist, verify deployment/runtime when available; if not available, explicitly mark verification incomplete. Never claim a successful live check without observing it.
8. Update placement-tracker.json after each batch and append a run log. Record commit IDs and report paths; resume from checkpoint, do not blindly repeat writes. Use bounded retries for temporary failures (up to 3 with increasing intervals); switch tasks if unsuccessful. Stop on inconsistent baseline, insufficient evidence, permissions, persistent tool errors or limits. Do not attempt to bypass restrictions.
9. Continue while execution and included usage permit. No artificial quota: prioritize accuracy over throughput. If the environment ends the task, saved checkpoints should permit resumption.

## Morning report
Report actual counts by approved, candidate_pending_review, retained_original, deferred, rejected, and unexamined. List each investigated sheet by source ID/part, action, measured improvement in stated units, confidence, remaining concerns, report link and commit. Highlight medium-confidence and problematic joins. Include live review URL, exact deployment verification status and all blockers. Never imply a human approved unattended work. Leave production untouched.

## Rollback
Original anchors are in data/baseline-1901.json and placement-tracker.json. Prior review.html blob at start of trial: 58cfeb143202d66490f76fd8eb73de362c788212. Revert only the affected candidate entries and whitelist memberships, not unrelated approved work. Checkpoint the resulting state.
