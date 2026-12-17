# Workstation, source cache and recovery

## Immediate recovery before erasing the Mac
The 2026-12-17 morning summary reports 149 new attempts, of which 105 are in GitHub checkpoint 81f78cd and 44 were local. As of the remote check, data/controls/east-screen-01.json, data/controls/east-screen-02.json and data/controls/source-187-01.json are absent on main. Preserve their original bytes and any local tracker/run-log changes, scripts, observations and compact previews. Check both the main clone and Codex worktrees. Do not overwrite the newly approved Sheet 49 when reconciling the old local tracker. Merge by full entry key and retain new remote approvals. Keep the morning report separately. A summary does not replace control evidence.

Run these read-only commands on the Mac before pulling or wiping:
    git -C ~/iowa-old-houses-lab status --short
    git -C ~/iowa-old-houses-lab worktree list
    df -h /
Use an external disk or the lab's authorized GitHub connector for compact project backup. Verify files on the destination before erasing. Do not publish private files, credentials, or raw data to the public repo. A local commit alone is not an off-device backup.

## Suggested clean setup
A dedicated local macOS account with no iCloud synchronization; Git, Python 3.9+ with Pillow, NumPy, pyproj, Shapely, a current CA bundle, Node for existing viewer integrity checks, and only the software actually needed. Keep dependency environments separate and reproducible. The user chooses whether to erase the Mac or use an external drive. No reset is required to use this policy.

## Directory layout (outside the Git repository)
- ~/oih-data/archives: the three original LOC ZIP archives, never edited. Prefer an external disk for long-term archives; set OIH_ARCHIVE_DIR to that directory.
- ~/oih-data/reference: original geographic study exports; retain the two JSON files, metadata, dates, and extents. Add reference exports in bounded geographic batches.
- ~/oih-cache: regenerable working copies and derived imagery, or set OIH_CACHE_DIR to an external disk directory.
- In the lab repository: durable code, compact observations, reports, decision logs and useful previews. Scratch/cache folders are ignored by Git; never put the only copy of a report in them.

The Library holds Des-Moines-Sanborn-1901-Part-01-of-03.zip, Part-02-of-03.zip and Part-03-of-03.zip (about 1.38 GB total), oih-sheet28-study.json and oih-sherman-study.json. Download manually via the authenticated ChatGPT Library onto the chosen drive. A separate Codex process cannot be assumed to have access to that Library. Validate all archives and their contents before relying on them; use one scan at a time rather than extracting the entire collection. Canonical identity includes volume/source scan and placement part. Do not substitute a full scan for an IIIF crop without recomputing the pixel-to-viewer mapping.

## Cache helper
The standard-library Python helper scripts/lab-cache.py has these commands:
    python3 scripts/lab-cache.py status
    python3 scripts/lab-cache.py check
    python3 scripts/lab-cache.py scan 02629_01_1901-0049
    python3 scripts/lab-cache.py fetch 'https://tile.loc.gov/...' --kind jpg --max-mib 32

The check command exits unsuccessfully if the configured reserve or cap prevents further work. The scan command finds an exact source basename in local ZIPs and extracts that one member only, with a provenance sidecar and SHA-256. If naming differs, inspect the ZIP member list instead of guessing; ambiguous matches fail closed. The fetch command caches a bounded HTTPS request from the supported public LOC/Iowa GIS/ArcGIS hosts, with exact URL, format, size and checksum. It verifies hits and never retries automatically. JSON and basic image signature checks are not a full image decode: verify dimensions, CRS/returned extent, and the actual response before scoring. For GIS export JSON, use its actual extent and image URL; retain metadata and validate imagery separately. Keep original archival bytes and analysis variants distinct. For a source failure, use the local archive or a known original archival endpoint, then defer if still unavailable. Never disable TLS certificate verification.

Defaults are a conservative 8 GiB minimum free on the Mac and cache volume (12 GiB preferred), and 6 GiB cache cap. OIH_RESERVE_GIB and OIH_CACHE_GIB can be set by the operator; do not lower the reserve to evade a blocker. External cache storage does not eliminate the Mac's need for working space. Check free space before a run, between clusters, and before large writes. Use bounded downloads and actual free space, not Finder estimates. No automatic eviction; inventory and remove only confirmed regenerable cache items with operator approval. Keep archives and durable evidence separate. Avoid duplicate full-resolution scans, huge rendered mosaics, and repeated package installations.

## Durable checkpoint contract
Before starting a new cluster, save the last completed cluster's scripts, controls, tracker and notes in the lab and verify the commit is readable on GitHub. Use unique run/experiment IDs and compact reproducible reports. Store checksums and reproducible source requests, not all downloaded pixels. At closeout record remote commit, any remaining local-only paths, disk free, data availability, and pending review. Back up unique external source material separately; the public repo is not the backup location for private data or large binaries.
