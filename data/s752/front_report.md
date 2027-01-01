# Street-front picture report — section s752 (Malik Mahmud Ring Road)

## 1. Pins and piece adjustments

### Skipped pieces (`skip`)
- `l1/0`: skipped because `l2/0` (2026-12-09) already covers 0–173 m continuously; interleaving `l1/0` (2026-08-19) caused a doubled edge on the L1 construction tower around 20–24 m.
- `r2/0`, `r2/3`, `r3/1`, `r3/2`, `r3/3`, `r3/4`, `r4/1`, `r4/2`: skipped because `r1/0` (2026-08-18) covers 0–267 m continuously; mixing `r2/0` at 0–24.5 m hid R1 and duplicated R4.
- `r2/1`, `r4/0`: skipped because `r3/0` (2026-07-18) already covers the same 290–430 m stretch; mixing `r2/1` and `r4/0` duplicated the R21 roof sign.

### Piece moves and depth (`move`, `depth`)
- `r3/0`: `move = -8`, `depth = 21`. Without a depth override, `front_strip.py`'s automatic depth search clamped `r3/0` to `-18.0 m` (putting the projection plane behind the camera and rendering 290–430 m black). Setting `depth = 21` restores the true distance to R19–R22 and eliminates parallax doubling on R21; `move = -8` aligns `r3/0` with `r1/0` at R19–R20.

### Wall pins (`right`)
- **right 40.2** (`[43.2, 40.2]`): sharp wall between the 4-storey white-and-black commercial building R5 (بۆیاخی ماسي) and the 2-storey yellow-ochre corner house R6.
- **right 137.8** (`[134.5, 137.8]`): sharp wall between the 3-storey cream-stone building R13 (Genesis) and the 2-storey white-and-black corner building R14 (عقارات سەدا موڵك).
- **right 307.4** (`[305.7, 307.4]`): sharp wall between the 3-storey white building R21 (dark roof sign ڕێکخراوی هاواری خێرخوازی) and the 2-storey white/cream house R22.

No wall pins were placed on the left side because no outlined building walls are visible in the solved left-side drives.

## 2. Walls that look wrong in the outlines

- **R9 (right 78.6–95.6 m in `outlines.geojson`):** Left unpinned. Between the pinned walls at 40.2 m and 137.8 m, R11 (in OSM, سەهەند بۆ دەرگا) and R12–R14 fit cleanly, while R9's right edge appears around 81.0 m (+2.4 m) and its left front corner (before side street 224-59) continues to ~100.5 m (+4.9 m past the 95.6 m outline edge). The picture shows two full bays (Original Electronic and خزمەتگوزاری وەستا ئەحمەد, ~19.5 m wide), matching `buildings_read.json` (78–100 m), so the SW wall of R9 in `outlines.geojson` is likely ~4–5 m too far NE (medium-high certainty; a photo seam at 92.5 m also passes through R9).
- **R6 (right 40.2–48.6 m in `outlines.geojson`):** Left unpinned. The right wall at 40.2 m is pinned, while the SW corner of the yellow-ochre house extends to ~51.0 m (~2.4 m past the 48.6 m box edge), possibly partly outline width and partly side-wall perspective (low-medium certainty).
- **R22 (right 307.4–317.6 m in `outlines.geojson`):** Left unpinned. With R21/R22 pinned at 307.4 m, R22's SW corner ends around 315.0 m (~2.6 m short of 317.6 m), likely slight foreshortening near the edge of the `r3/0` frame (low certainty).

## 3. Weak places

- **Left 85–504 m (L4, L6, L7, L8):** All four solved left-side drives (`l1`, `l2`, `l3`, `l4`) drove on the main carriageway inside the concrete underpass from ~85 m to 504 m, showing only the concrete retaining wall and dark overpass ceiling. L4 (149.6–175.6 m) is hidden behind the retaining wall (only a sliver of its roof peeks over around 145–150 m), and L6 (438.5–456.5 m), L7 (433.3–450.3 m), and L8 (428.1–445.1 m) are completely hidden behind the concrete underpass wall and dark ceiling shadows (they also sit along the cross street at Aram Interchange).
- **Right 430–446 m (black stretch):** A 16 m black gap where `r3/0` ends (422 m raw / ~430 m after pins) before `r5/0` begins (~446 m). There are no buildings here (landscaped Aram Interchange ramp/island).
- **Right 446–504 m (`r5/0`):** `check_drives.py` flagged `r5` as `ACROSS: stands 11 m beside its GPS`, but there are no buildings on the right side in this stretch (only the interchange ramp and distant apartment towers).
- **Right 22.5 m (seam in R3):** Minor seam across the BARZI AWIAR / TMC frontage in `r1/0`, though both edges of R3 fit within 1 m.
- **Right 297 m (R20/R21 wall):** Stands ~1.6 m past the 295.4 m box line; R19–R21 otherwise fit within ~1.6–1.8 m.

## 4. Boxes not matched with a building

- **L4, L6, L7, L8 (left side):** Cannot be matched in the street-front strip because all solved left drives are inside the concrete underpass below the upper service road.
- **Right side:** All 13 outlined buildings (R1, R3, R4, R5, R6, R9, R12, R13, R14, R19, R20, R21, R22) plus OSM building R11 (سەهەند بۆ دەرگا) are matched.

## 5. What wasn't done or couldn't be seen

- No upper-service-road drive exists in `photos-s752` / `cameras.json` for the left side past 85 m, so L4 and L6–L8 cannot be shown without fetching an upper-service-road drive (if one exists on Mapillary).
- The 430–446 m black gap on the right side was left unfilled because it is an empty interchange ramp with no buildings.
