# Street front report — section s770

## 1. Pins and drive settings (`data/s770/pins.json`)

- **`lane` — `r1/0`: `11`**: `check_drives.py` flagged `r1` as `ACROSS` (Mapillary wandered 20 m across the road vs 6 m in GPS, placing cameras on top of the right-side buildings at `c = 15–20.5 m`). Setting `r1/0` to `c = 11 m` (the right-side service road carriageway, matching GPS median `+11.5 m` and OSM ways `1332652931`/`1332652935`) restored clean widths and unclipped facades from `R10` to `R25`. (`r2/0` covers `-58` to `-19 m`, before the `0–619 m` strip.)
- **Left pins**:
  - `left [284.2, 284.3]`: SW corner of `L12` (8-storey light-grey Rawaz Hotel) at side street `234-21`.
  - `left [400.5, 402.9]`: SW wall of `left 14` (Harem Hospital, OSM way `1339486651`), correcting a ~2.4 m drift in `l1/0` around `350–405 m`.
  - `left [449.2, 450.0]`: NE wall of `left 16` (3-storey blue-glass Yousif Co. building, OSM way `1339486653`).
- **Right pins**:
  - `right [81.5, 85.8]`: SW wall of `R4` (5-storey terracotta-and-cream BANNA building).
  - `right [406.5, 402.4]`: NE corner of `R10` (2-storey house with terracotta-orange roof overhang above the concrete retaining wall).
  - `right [482.0, 469.7]`: SW wall of `R14` (2-storey cream house with hip roof before the retaining-wall gap).
  - `right [541.0, 535.8]`: shared wall between `R19` (white/red Barzi Awiar / TMC corner building) and `R20` (beige house with brown metal garage gate).
  - `right [603.9, 603.9]`: shared wall between `R24` (dark-glass Original Electronic) and `R25` (1-storey white car workshop `خزمەتگوزاری وەستا ئەحمەد`).

## 2. Walls that look wrong in the outlines

### Left side
- **`L6` (KAZIWA MART, 1 floor) — outline `171.8–185.8 m`**: In the street picture KAZIWA MART stands at **`183.0–193.0 m`** (~10 m wide), flush against `L7`'s NE wall, with the corner `171.8–183.0 m` open in front of a set-back 1-storey white building (`168.5–179.0 m`). High certainty (`L7` SW wall at `204.2` vs `205.1 m` and `L11–L12` confirm the strip is aligned here).
- **`L7` (6-storey cream commercial) — outline `189.9–205.1 m`**: NE wall touching `L6` stands at **`193.0 m`** (~3.1 m SW of `189.9 m`); SW wall stands at `204.2 m` (within 0.9 m of `205.1 m`). Medium–high certainty.
- **`L8` (2-storey CARS WAY, outline `207.0–219.2 m`) and `L9` (2-storey weathered grey-white building, outline `219.2–227.1 m`, marked `guess`)**: In the picture `L8` touches `L7` at **`204.2 m`** and ends at **`216.2 m`** (~12.0 m wide, matching its 12.3 m box width but shifted ~2.8–3.0 m NE; there is no 1.9 m gap between `L7` and `L8`). `L9` runs **`216.2–226.4 m`** (~10.2 m wide vs 7.9 m box; its SW wall fits `227.1 m` within 0.7 m). Medium–high certainty.
- **`L10` (6-storey Hotel Coral, outline `227.9–243.9 m`, marked `guess`)**: NE wall fits at `227.0 m` (within 0.9 m), but SW wall ends at **`240.5 m`** (~3.4 m narrower than `243.9 m`), leaving a gap before `L11` (`249.5 m`). High certainty (older Mapbox imagery did not show Hotel Coral).
- **`L18` (2-storey French Garden sales pavilion, outline `492.4–508.4 m`, marked `guess`)**: Stands at **`490.2–502.5 m`** (~12.3 m wide vs 16.0 m box; ~2.2 m NE on the NE edge and ~5.9 m narrower on the SW edge). High certainty (`left 16` immediately NE fits within 0.8 m on both walls, and `L19` immediately SW fits within 1.3 m on its front corners).

### Right side
- **`R17` (3-storey curved-balcony building, outline `501.8–508.8 m`)**: NE wall against `R16` fits at `501.0 m` (within 0.8 m; `R16` fits `491.0–501.4 m` within 0.5 m on both edges), but `R17`'s SW wall extends to **`~514.5 m`** at side street `224-63` (~5.7 m wider than `508.8 m`). High certainty.
- **`R20` / `R21` shared wall (`R20` outline `535.8–545.2 m`; `R21` outline `545.9–555.6 m`)**: Both outer walls (`535.8 m` and `555.6 m`) fit to `0.0 m`, so total width `19.8 m` is exact, but the wall between `R20` (beige house with brown garage gate) and `R21` (4-storey white Masi Paint) stands at **`~543.2 m`** (~2.0–2.7 m NE of `545.2–545.9 m`). Medium–high certainty.
- **`R22` (2-storey tan corner house, outline `557.7–563.2 m`)**: NE edge fits near `558.5 m` (within 0.8 m), but SW corner extends to **`~567.8 m`** at side street `224-61` (~4.6 m wider than `563.2 m`). High certainty.
- **`right 24` (Original Electronic, existing OSM way `783472240`, white box `580.0–593.0 m`)**: In the picture Original Electronic stands at **`592.5–603.9 m`**, touching `R25` (`603.9–613.4 m`, exact fit). The existing OSM building way sits ~12 m too far NE over the walled empty plot. High certainty.

## 3. Weak places

- **Left `0–100 m`**: Goizha City towers (`left 2`, `left 3`) sit far back behind fences and trees (`c ~ 73–74 m`), causing parallax seams/doubling at `15–25 m` and `55–65 m`.
- **Left `235.5 m`**: Photo seam down the middle of `L10` (Hotel Coral, `HOTEL CO | RAL`) with a slight vertical step.
- **Left `510–540 m`**: Top floors of `L19` (16-storey tower under construction) rise above the 27 m strip ceiling and are cut off at the top.
- **Left `560–619 m`**: Passing cars and slight hoarding-text repetition at seams along the French Garden construction fence.
- **Right `0–4.3 m`**: Narrow 4.3 m black strip at the start of the right side (inside the `50 Mahabad` side-street gap; no building).
- **Right `49–53 m` and `64.5–85.8 m`**: Photo seam around `74 m` inside `R4` (BANNA) stretches/repeats part of the `BANNA` facade (`64.5–85.8 m` vs 12.4 m box) and leaves a narrow sliver of its side wall at `49–53 m`.
- **Right `240–619 m`**: Upper sky above ~10–15 m is black because the service-road camera is close to the retaining wall and buildings; all 1–3 storey buildings and ground-floor shops are visible, while the top parapet of 4-storey `R21` (`543–556 m`) is slightly clipped.
- **Right `531.5 m`**: Photo seam inside `R19` repeats letters in `TM/TMC` and `ODERN CA/ODERN CARGO`.

## 4. Boxes not matched

- **`R1` (Pristine, `-17.6` to `-0.6 m`)**: Lies before `0 m`, outside the `0–619 m` strip.
- Every other yellow box (`L6–L12`, `L18–L19`, `R4`, `R10–R14`, `R16–R17`, `R19–R22`, `R25`) is matched with its building.

## 5. What wasn't done or couldn't be seen

- Only `data/s770/pins.json` and `data/s770/front_report.md` were written; `outlines.geojson` and `outline.json` were left untouched per the playbook.
- Upper floors of `L19` (16-storey tower) and the top edge of `R21` are outside the camera field of view; lower fronts of `L2–L3` and `L12` are partly screened by trees and hedges.

## 6. Claude's repair (1 Jan 2027)
Section 2 above is Gemini's. Several "walls that look wrong" were wrong outlines: L7, L8, L9, L11, R4 and R17 were read again on the satellite picture, and Original Electronic (R24) got an outline of its own.
Pins: left 202.5 = 201.0 (L7's far wall, Qalib's building); right 59.0 = 73.4 and 71.2 = 87.0 (BANNA's two corners); the others are Gemini's.
