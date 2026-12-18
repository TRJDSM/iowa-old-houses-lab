# Browser and recovery verification · 20261218T0326Z

Base 45457f0fe0cc97c3b2937e4f9371e706f24102a7. No real-world parameters fitted. All measurements use frozen placements or synthetic ground feet. No tracker or viewer changes. The files in this directory are local evidence pending preservation authorization. No rollback of placements is needed.

## Safari replay

Safari 18.6 on the Mac, Leaflet 1.9.4. A loopback-only harness extracted SCV and PBX directly from review.html blob 7bf06210e198b0c6c93ca94ddfa660a86dc10e0c. It loaded only 63 and 73 in viewer order with unchanged anchors, orientation and masks. It replayed the exact LOC full JPEG response bytes from cache under local paths. Both 2400-wide reference responses matched the historical SHA-256. The smaller requests are contemporary. This tests actual browser sampling and canvas composition, without testing production, network behavior, CSS compositing over a basemap or physical mobile hardware. Captures are canvas PNGs, not OS screenshots.

Fresh iframe contexts emulated viewport and window.devicePixelRatio, with animations disabled. Center 41.60584, −93.635. Sequence IDs 0/1 are 1280×800 DPR 1, 2/3 are 1280×800 DPR 2, 4/5 are 390×844 DPR 3 capped at 2. Even sequences follow zoom 15 → 18 → 15, odd ones 18 → 15 → 18. State suffix is zero-based step. The 18 states all loaded both images, no failures. Each has isolated canvas draws reusing the loaded layer entries and the actual combined SCV buffer. The isolated draws are diagnostics, independent of the combined capture. Each image width maps to a URL and digest in [safari.json](safari.json), which also contains retained/current PBX, corners in padded CSS pixels, canvas offsets, actual dimensions, browser details and 54 capture hashes. The matrix is the first corner plus the two corner differences times u and v, scaled by effective DPR. Timing includes a deliberate settle wait.

| Effective DPR | 63 low / high | 73 low / high |
|---|---|---|
| 1 | 150×176 / 900×1056 | 150×176 / 900×1059 |
| 2 | 200×234 / 1800×2112 | 200×235 / 1900×2236 |

### What changed

All six matched final zoom/configuration pairs showed different visible coverage when the first zoom changed. The composite alpha-presence XOR counts at zooms 15 and 18 respectively were 534 and 9,575 backing pixels at desktop DPR 1, 1,802 and 39,359 at desktop DPR 2 and 1,802 and 21,122 at emulated mobile DPR 3. Counts include margins and antialiasing. They do not measure lost building area. Fresh PBX on the current response differs from the stored first-load result on transitions. Returning to the original zoom within a sequence reproduced coverage. Five of six combined round trips had identical PNG hashes. Sequence 0 changed RGB on 20 pixels by at most four levels without changing alpha. Small color differences alone do not establish clipping.

[Edge evidence](edges.png) shows two actual losses. Blue-gray denotes transparency. Pixel indices below are zero-based in the padded canvas, and UV uses the unrotated image.

- **73, south of May near the 1500 label.** The verified JP2 shows a yellow footprint roughly from u=.009 to .042. The static mask allows the entire mark. Stored left trims at effective DPR 2 are .03750 after a low start and .02083 after a high start. Both remove part of the building. At zoom 15 the point (.028,.202) on desktop went from alpha 0 to 255 at (1778,1045), also reproduced on mobile at (442,1111). Desktop DPR 1 trimmed .03333 for either start. The building is outside the chosen high-zoom viewport. A conservative box [.008,.043]×[.167,.224] is separated from the nearest other static footprint (79) by about 2.26 grid metres under the current geometry. The 79 preview shows the opposite side of May. No alternative current coverage identified. This does not certify the historic location.
- **63, 13th Street.** The image top becomes the displayed east edge. At desktop DPR 1 top trim changed from zero to .02482, hiding street-edge ink at zoom 18. At (.15,.018) the composite pixel (1099,672) changed from alpha 255 to 0. The 13th/Clark SW control itself remains inside. Sheet 69 overlaps here and depicts the street, but identity and visibility of every omitted mark remain unverified. The opposite 16th Street margin includes street and scale annotations. On 73 the remaining margins include street lines, labels and borders. No complete inventory of edge symbols or accessories is claimed.
- The static cutoff at u=.95003 on 63 excludes parts of building rows and small structures near the shared edge with 64n. The 64 preview shows corresponding patterns around Gordon and adjoining blocks, and its mask begins at u=.04973. Three diagnostic positions on 63 at (.970,.374), (.968,.168), (.973,.504) project to approximately u=.067–.068 on 64n. Static overlap is plausible, but exact footprint preservation was not verified in a rendered 64n composite. These exclusions are separate from PBX. No other neighbors were loaded into the browser.

JP2 source records, volume 1, exact LOC stems and SHA-256 below. Maps courtesy of Library of Congress, Geography and Map Division.

```
02629_01_1901-0063 54690279da0da03b2dd26e88af9ca862039b0cef7cfab13dd0fabb980670abf6
02629_01_1901-0073 b9abe5ed28f57631edb56ed66b2cb69246887c1deb2cb9e2b794c2970c015ab0
02629_01_1901-0064 3f72e0b05653bd3313e5b4feb3fc39b7465e464b852f54fa5ee236a881faedb9
02629_01_1901-0069 2235e64a0f4503f8cb469ba0d10e8a6e87ebfcdfe7459c32fb744faadae431ad
02629_01_1901-0079 c4aff8a6942db876875ff917ed0a0fa15eaada5fdf7927d9edd9c579930da939
```

### Controls and joins

[points.csv](points.csv) deduplicates exact UV per sheet (19 absolute picks, 10 distinct 73 seam locations and three 63 counterparts). The 576 projections all passed static and retained PBX tests. PBX margin uses the current thumbnail scale. The nearest approach was 0.9585 thumbnail pixel for 63 at 13th/Clark SW. All 438 in-viewport checks had full alpha on the isolated and combined canvases. The other 138 were off screen, not reported as observed. Zoom 15 includes all 32 points. At zoom 18 the mobile frame excludes the two 14th ties.

Screen coordinates use rounded Leaflet anchors plus the canvas offset. Rounding shifted predictions by at most 0.6423 CSS pixel from continuous interpolation. On isolated images a 19×19 backing-pixel patch sampled from the delivered JPEG by inverse mapping was correlated against the real buffer over ±3 pixels in both directions. At correlation ≥.8 all 420 usable comparisons peaked at zero integer shift, including all 150 in-view zoom 18 checks. Observed patch position equals predicted CSS plus the signed device delta divided by effective DPR. The other 18 low-resolution checks are inconclusive. This is a local consistency check at pixel resolution. It cannot establish subpixel registration, feature identity or the exact geographic location of ink.

At desktop zoom 18 the two original 14th/Clark tie pairs are 20.85 and 22.29 CSS pixels apart (SW, SE) and the 13th/Clark SW pair 38.11. Those separations agree with the scale of recorded 9.318, 9.962 and 17.026 m discrepancies. Neither rounding nor clipping of these point centers explains them. Both identity and geographic alignment remain open.

## Synthetic experiment

See [pre-scoring rules](design.md), [decision counts](decisions.csv) and [all models](bench/metrics.csv). Translation magnitudes per axis were 16–36 and 9–23 ft with randomized signs, rotations ±.020–.048 rad, scale perturbations ±2.2–4.5%. The affine family adds unequal scales and shear. Full-support cases have 20 fit and 12 selection samples, sparse cases 4 and 4. Clustered observations occupy 22% of each span in one quadrant. Incorrect associations shift every fifth record 45 ft along one axis in both sets. Additional tests include correlated reference translation on unchanged truth, increased pick noise, quadratic deformation and an unsampled eastern strip with up to 48 ft of northing distortion. These are constructed challenges with equal family counts, not estimated population frequencies.

Recovery runs in a separate isolated Python process in a temporary directory. It receives shuffled, unlabeled arrays over stdin. Only the parent holds transformations and seed. Scripts, input digest and seed commitment precede recovery. Predictions are saved and hashed before constructing the scoring grid and revealing labels. A second execution verified all five benchmark files byte for byte. Independence is procedural. The same author designed the cases and estimator and knows the distributions. There was no external custodian or adversarial process sandbox. The recovery code uses point-level medians and a robust 7 ft reweighting cutoff, without modeling the simulated paired covariance. It does not test feature extraction, datum error, joint network adjustment or the browser.

- 312 trials × 255 grid points. 161 moves, 26 retains and 125 deferrals. Of 187 decisions, 44 exceeded the predeclared case p95 warning level of 15 ft. Those comprise all 22 shared-bias moves, two accepted bowed cases and 20 accepted unseen-edge cases. No calibrated confidence claim is warranted.
- Decided-only pooled median / p95 / worst 1.40 / 35.17 / 52.65 ft. Mean signed east/north −0.98 / +0.72 ft. Opposing signs cancel. Boundary p95 37.94 versus interior 32.45 ft. In metrics.csv, policy leaves deferred cases unchanged, giving a different all-case p95 of 51.76 ft. Do not interpret deferred originals as recovered placements.
- Ordinary and noisier unbiased unchanged trials had no false moves, but shared reference bias caused 22 false moves out of 24. Spatial separation alone cannot remove source bias. Sampling gaps defeated global spread checks. In the 20 accepted unseen-edge cases, median 1.73 ft concealed a boundary p95 of 49.91 ft. Require cross-lineage checks, explicit spatial support and edge evidence.
- Under combined similarity truth, fixed similarity p95 was 3.64 versus 4.20 ft for robust affine. Under affine truth the ordering reversed, 36.59 versus 4.29 ft. With bad matches robust affine improved over ordinary affine (7.34 versus 20.47 ft p95) but robust similarity did better still (5.46). All bad-match decisions deferred because validation was also contaminated or support failed. Do not relax validation based on knowing the synthetic truth.

## Reproduction and next decision

Run from the lab root with the verified environment. Check the disk guard first. The scripts under experiments/verification are standalone. Use a fresh output directory for each trial. For the browser, cache the viewer's two cdnjs Leaflet 1.9.4 minified assets as leaflet.js and leaflet.css under ~/oih-cache/verify-45457, verifying hashes against safari.json. Run sources.py and edges.py, then replay.py with a new replay number such as replay2. The server binds loopback, launches Safari and exits after six sequences. Run analyze.py and witness.py with that replay name and a new existing evidence directory. Source cache, full captures and neighbor previews stay outside Git. New response bytes require a distinct acquisition record. Exact timings and browser rasterization can vary.

Run the following for the synthetic reproduction. It writes a decision summary alongside the temporary benchmark directory, so give it a fresh parent.

```sh
python scripts/lab-cache.py check
trial=$(mktemp -d)
python experiments/verification/benchmark.py "$trial/bench" 9165225194490209159
python experiments/verification/check_scores.py "$trial/bench"
```

**Ready for a limited correspondence study, not unattended correction or publication.** Acquire a bounded northern reference batch (the two local study exports stop south of Clark) and independently establish the May/Clark lot sequences and right-of-way sides using dated plat or street records plus corroborating imagery. Verify distributed JP2-to-IIIF landmarks before transferring picks. Start by testing the three disputed Clark identities against both street sides and printed dimensions without adjusting anchors. Keep old controls exploratory. Reserve fresh outer evidence on both sheets including Forest and the west margin, and a separate reference lineage. Defer fitting if these cannot be supported. Keep the PBX defect in a separate rendering investigation. Never compensate for it by moving the map.
