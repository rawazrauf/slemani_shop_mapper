# Front Picture Report — Section 421 (Salim Street)

## 1. Pins

### ACROSS / Lane Fixes (`lane`)
- **Left drives `l1/0`, `l3/0`, `l3/1`, `l5/0`, `l5/1` (`lane: 18`)**: `check_drives.py` flagged `l1` (11 m beside GPS), `l3` (16 m beside GPS), and `l5` (wanders 22 m across the road, up to `c = +47.4 m` behind the buildings). On the Mapbox satellite grid, the north carriageway of Salim Street runs between `c = +11 m` (central median) and `c = +21 m` (north curb/parked cars), with moving traffic in the outer lane at `c = +18 m`. Setting `lane: 18` for all pieces of `l1`, `l3`, and `l5` first brought optical depth (`fronts at`) close to zero across the north side.
- **Right pieces `r4/0` (`lane: 3`), `r4/1` (`lane: 4`), `r4/2` (`lane: 4`)**: Although `r4` was not flagged by `check_drives.py`, Mapillary placed `r4/0` up to `c = +25 m` (440–450 m) and `r4/1` at `c = +15–21 m` (533–566 m), behind the south-side building fronts (`c = 14–18 m`), causing a 40 m black gap across `R19` and `R21` and a 13 m black gap across `R14`. On the satellite grid, the south carriageway sits at `c = 0` to `+6 m`; pinning `r4/0` to `lane: 3` and `r4/1`, `r4/2` to `lane: 4` restored the full frontage with zero black gaps across any building.

### Piece Shifts (`move`) and Skips (`skip`)
- **`l1/0` (`-7`), `l2/0` (`-5`), `l3/0` (`-9`), `l3/1` (`-7`), `l4/0` (`-5`), `l5/0` (`-6`)**: Shifted left-side pieces west to align `L2` Mosque (`27.3–46.2 m`), `L4` Sagrma (`55.5–72.5 m`), `L8` Suli Grand (`153–207 m`), `L10` Saholaka (`218–286 m`), `L15` Mihrako (`368–389 m`), `L16` Sega (`390.5–404.3 m`), `L17` London (`404.3–414.3 m`), `L19` Violet (`432.3–454.3 m`), `L20` Mali Agha (`454.3–467.2 m`), and `L22` SCCI (`534.2–556.2 m`), removing the double Farhad Building seam at 360 m.
- **`r4/0` (`-8`), `r4/1` (`-10`), `r4/2` (`-9`)**: Shifted right-side `r4` pieces to match `check_drives.py` (`move = -10 m`), aligning `R12` Talary Zarya/Jameson (`367–409 m`), `R18` Tofiq Halwachi (`496–520 m`), `R19` Mandela (`523.5–535.5 m`), and `R21` Hotel Dilan (`545–561 m`).
- **`skip`: `r1/1` and photo `2609818329401229`**: Removed a sparse 9-photo piece (`r1/1`, bad depth `-18 m`) and its shared photo `2609818329401229` in `r1/0` that duplicated the `شاريى سالم` shopfront at 165–172 m.

### Wall Pins (`left` and `right`)
- **Left `534.2` m (`[534.0, 534.2]`)**: West corner of `L22` (SCCI / United Global Private Schools) to anchor the east end of `l5/0`.
- **Left `579.7` m (`[576.5, 579.7]`)**: West blank wall of `L24` (Khanzad Hotel / Snipers), pulling `L24` +3.2 m into its yellow box (`579.7–596.7 m`; 107% stretch).
- **Right `20` m (`[25.0, 20.0]`)**: Party wall between `R1` (Erbil Bank) and `R2` (Talary Brwa) (`in OSM` 20 m).
- **Right `120` m (`[125.5, 120.0]`)**: West edge of `R5` (`شاريى سالم` / Zanko Brand, `in OSM` 120 m).
- **Right `274` m (`[274.0, 274.0]`)**: West corner of `R9` (`تەلاری سید قادر` / Dilshad Hotel, `in OSM` 274 m).
- **Right `523.5` m (`[523.5, 523.5]`)**: East corner of `R19` (Mandela, yellow box `523.5–535.5 m`).
- **Right `594.5` m (`[589.5, 594.5]`)**: West corner of `R23` (`بستنی گامێش` / Zewe, yellow box `578.5–594.5 m`; 108% stretch).

## 2. Walls That Look Wrong in the Outlines
- **`L5` east wall (`90.5 m` in `outline.json`)**: On the street photos and Mapbox satellite (`sat_L060`), Castello extends east to `~103 m` before the side road; the step-3 outline stops ~12 m short. Left unpinned.
- **`R14` (`436.8–450.8 m` in `outline.json`)**: In the street front, the 3-floor `The Black Zone Barber` building stands around `419–427 m`, while `427–443 m` is the adjacent grey graffiti compound wall. Left unpinned.
- **`R16` (`465.3–481.3 m`, guessed in `outline.json`)**: The 5-floor blue-glass building appears around `456–472 m`, ~8–10 m east of the guessed outline. Left unpinned.
- **OSM `R10` (Talary Karokh, `in OSM` `280–308 m`)**: The building continues west to `~320 m` in the photos (`~12 m` longer than the OSM polygon).

## 3. Weak Places
- **Right `59–64 m`**: Narrow 5 m black gap over the side street between `R3` and `R5` where `r1/2` ends and `r3/0` begins (no building stands in this gap).
- **Minor photo seams**: Slight local duplication at `L20` (`ماڵی ئاغا` around 460 m), at the `r4/0`–`r4/2` join on `R16` (448–462 m), and on the bull logo of `R23` (575–580 m).
- **Street-level occlusions**: A white truck partially blocks the lower floor of `L12` (Talary Shan, 315–325 m), and parked cars partially block ground-floor signs along `L10` (265–285 m) and `R19` (528–535 m).

## 4. Boxes You Couldn't Match
- None completely unmatched: all 13 yellow outline boxes and all `in OSM` boxes match their buildings, with the outline offsets on `L5`, `R14`, and guessed `R16` noted in Section 2 above.

## 5. What You Didn't Do or Couldn't See
- Upper floors of taller buildings (5–9 floors, including `L12`, `L15`, `L17`, `L22`, `L24`, `R1`, `R18`, `R21`) extend above the dashcam's vertical field of view and appear cropped at the top of the strip.
- `r4/3` (`624–637 m`) lies past the 603 m section boundary and was automatically dropped by `front_strip.py` because the car barely moved.
- No outlines, scripts, or photos were modified; only `data/s421/pins.json` and `data/s421/front_report.md` were edited.
