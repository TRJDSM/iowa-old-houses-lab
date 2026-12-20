# Using 1891 in the local 1901 workflow

The imported 1891 imagery is an attributed, distinct comparison layer. The 1901 placement and approval records remain authoritative. Source details and recovery instructions are in [README.md](README.md).

From the lab root with the existing Python environment:
```sh
~/oih-env/bin/python -B scripts/reference_1891.py > ~/oih-results/1891-reference-current.json
~/oih-env/bin/python -B scripts/reference_1891.py --key 'g02629190102:02629_02_1901-0165:'
~/oih-env/bin/python -B scripts/reference_1891.py --point -93.600 41.590
```

The attached historical lookup snapshot ([coverage-1901.json](coverage-1901.json)) uses the 249983d viewer. It records 109 overlaps, 47 at least half covered and 24 at least 90% covered. Regenerate the lookup after a placement or mask revision. The command uses the existing Shapely dependency and local JSON only. It includes ordinary footprints, the explicit Full Map rollback overrides and the linked 47/65 Revised display overrides. It does not measure dynamic PBX or rendering.

For a new placement, inspect intersecting 1891 pages and their session/score metadata before opening imagery. Reidentify a stable building, frontage, street or alley on both original editions. Compare each reference independently against dated control where available; flag shared parcel/aerial ancestry. Never import 1891 coordinates as automatic corrections. The 1891 source median of 12.9 ft describes leave-one-control-out consistency, and 3-point fits and spline regions have no such scores. Some individual omitted controls have extreme errors. No new geographic approvals result from this data import.

The original 1891 mosaic is held as three private Library parts; use windowed reading only if materialized locally. Do not commit imagery, redownload the complete mosaic routinely, or install packages solely to run the lookup. The online layer uses the existing provider and preserves attribution.

For Phase 8, the 1891 Page 39 footprint contains both north Walnut probes of the 156/165 investigation, while Page 35 covers Court references. Page 39 only has three controls; Page 35 has a 30.66 ft median withheld error and 226.15 ft maximum. Assess the original ink and independent historic position before treating either as an anchor. 175/176 and 185 do not intersect the saved 1891 masks. 
