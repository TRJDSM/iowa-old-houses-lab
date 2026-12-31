# One-sheet efficiency test

Research start: d0993ecf9edffd08ab4b6b6dc6dd85177e4d7f9e. Scope: exactly Sheet 226. No new placements or approval changes. The 89 approval locks matched the current tracker. Both sites remain at 89.

## Local workflow

The previous offline command had a multi-sheet default and optional full JSON output. The new optional checkpoint mode forces one explicit sheet, writes a complete atomic receipt outside the repository, and prints a compact diagnostic. It reuses the receipt only when the sheet, code, runtime and input hashes are unchanged. Stale receipts are retained. The computation is diagnostic; publication still requires independent geographic and coverage checks.

Run in a plain Mac terminal from a checkout containing this update (use the existing virtual environment):

```sh
cd ~/iowa-old-houses-lab
mkdir -p ~/oih-data/one-sheet
~/oih-env/bin/python -B scripts/offline_trials.py 226 --checkpoint ~/oih-data/one-sheet/226.json
```

Do not run this against a stale checkout; preserve local history and dirty files during synchronization. Repeating the same command reuses the receipt. If the inputs changed, choose a new receipt name. No AI calls, network requests, billing changes or site changes occur in this command. The output includes an elapsed local calculation time, which is not a subscription usage reading.

## Test results

Executed on the hash-verified research inputs with Python, NumPy and pyproj available in the working environment. First run wall time 0.470 s, calculation 0.0294 s, stdout 539 bytes. Second run 0.341 s, stdout 540 bytes; no refit. The complete receipt was 10,755 bytes, including input fingerprints, and the JSON result alone about 5,047 bytes. Compact output avoids importing the full diagnostic into every AI turn. No user allowance percentage was accessible, so these measurements do not demonstrate a five-percent subscription budget.

Sheet 226 remains deferred. All four models have held or locked-join regressions. Affine has held RMSE 19.34 -> 2.56 m and locked 225 joins 10.91 -> 2.57 m. The S 4th/Garfield NE join goes 1.99 -> 4.64 m and SE 2.38 -> 3.57 m. The held S 4th/Garfield NE and S 4th/Jackson NW checks worsen. Same cadastral source; no new independent control. The existing mask clips churches and the far-east geography is unresolved. No new crop or publication attempted. See the [exact numeric result](diagnostic.json).

All ten tests in test_offline_trials.py passed. Two labels with --checkpoint were rejected without producing a receipt. Available partial suite: 23 tests, 22 passed, one inspection test failed because the host lacks Shapely. No dependencies installed and no full suite or browser replay claimed.

## Next use

For one authorized sheet, first execute the offline command without Codex. Open a fresh short session only if the result warrants further evidence or a release. Save findings immediately. Use the smallest relevant crops, read one receipt and avoid full logs, bulk research and repeated measurements. Check quota before and after; a hard subscription-percentage limit cannot be imposed from this script. Stop after that exact sheet, including a specific blocker if necessary. User review remains mandatory for approval.
