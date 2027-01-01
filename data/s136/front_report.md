# Section 136 street-front picture report

## 1. Moves and pins

- **`move`: `{"l2/0": -12.0}`** — In the initial build (`l2/0` at `216–443 m`), there was a 10 m black gap at `193–203 m`, the Ahmad Haji Ali Mosque minaret was duplicated at `203 m`, the SW corner of the ICFT beige LED-screen block (`Way 408049042`, `s = 197.2 m`) sat at `211 m`, and the highway overpass bridge sat at `371–388 m`. Moving `l2/0` by `-12.0 m` closes the `193–203 m` black gap completely, places the SW corner of ICFT at `199 m` (within 1.8 m of OSM `Way 408049042` at `197.2 m`), aligns the NE end of ICFT at `292.5 m`, and places the overpass bridge at `359–376 m`.
- **Wall pins (`left`, `right`)**: None needed.
  - On **left (`l1/0`)**, Hotel Azadi's NE edge (`92.5 m` vs OSM `93.0 m`) and Ahmad Haji Ali Mosque (`126–164 m` vs OSM `125–164 m`) are already within `0.5–1.0 m` of OSM.
  - On **right (`r1/0`, `r2/1`, `r2/0`, `r2/3`)**, `39 Jamal Erfan Street` is dead-on at `269 m`, the highway overpass bridge sits at `352–368 m`, and `Talari Hunar` (`Way 764572246`) aligns at `116–224.5 m` (within ~3.7 m on its curved NE wing set 35+ m back from the road).

## 2. Walls that look wrong in the outlines (left unpinned)

Because `l1/0` is anchored within `0.5–1.0 m` on Hotel Azadi's NE edge (`92.5 m`) and the Mosque (`126–164 m`), the ~3.5–4 m shift on the `L2–L4` yellow boxes (all three marked `guess` in step 3 because Mapbox satellite imagery predates them) points to the guess outlines sitting slightly too far NE rather than the picture being off:

- **L2 / L3 (Azmar Holiday / MOTEL HAWLER)**: Outline wall is at `42.9 m`; in `left_000.jpg`, Motel Hawler's SW corner begins at `37.5 m` (with recessed Azmar Holiday visible at `34.5–38 m`), ~5 m further SW (medium-high certainty, noting Azmar Holiday is recessed behind Motel Hawler's corner).
- **L3 / L4 (MOTEL HAWLER / Space toon)**: Outline wall is at `63.9 m`; in `left_000.jpg`, the wall between Motel Hawler (Olimp Gym) and Space toon is at `59.5 m`, ~4.4 m further SW (high certainty; Motel Hawler's width `37.5–59.5 m = 22 m` matches its outline width `21 m`).
- **L4 / L5 (Space toon / Hotel Azadi)**: Outline wall is at `73.7 m`; in `left_000.jpg`, the wall between Space toon and Hotel Azadi's blue-glass facade is at `70.5 m`, ~3.2 m further SW (high certainty; Space toon's width `59.5–70.5 m = 11 m` matches its outline width `10 m`).

## 3. Weak places

- **Left `191–216 m`**: At the `l1/0` → `l2/0` join (`~191 m`), the Mosque's far-NE minaret appears again obliquely on the left edge of `l2/0`, and the ICFT beige LED-screen corner block (`199–221 m`, set >60 m back from the road) shows repeated screen panels across two internal photo seams (`199–216 m`).
- **Left `250–292 m`**: The 15-storey curved ICFT tower (set 85–110 m back) has internal vertical photo seams at `256 m`, `273 m`, `279 m`, and `286 m` with slight horizontal repetition of window columns.
- **Left `359–376 m`**: Strong sun flare under the highway overpass bridge.
- **Right `105–116 m`**: Pedestrian overpass stairs and concrete pillar hide the SW corner of Talari Hunar.
- **Right `194 m`**: Small vertical roof step at the `r1/0` → `r2/1` join on the curved dark central facade of Talari Hunar; no building is missing or duplicated.
- **Right `216–224.5 m`**: The curved NE wing of Talari Hunar extends ~3.7 m past OSM `Way 764572246`'s NE end (`220.8 m`, white box edge `216 m`).
- **Black stretches**: None on either side after moving `l2/0` by `-12.0 m`.

## 4. Boxes that couldn't be matched

- None. Every yellow box (`L2`, `L3`, `L4`) and white OSM box (`Hotel Azadi`, `Ahmad Haji Ali Mosque`, `ICFT`, `Talari Hunar`) matched its building in `buildings_read.json`.

## 5. What wasn't done or couldn't be seen

- Upper floors of Hotel Azadi (`L5`) and the top of the ICFT tower (`L10`) are cropped by the camera's upper field of view.
- No outlines were edited in this step; the `L2–L4` wall offsets are recorded above for the mapper.
