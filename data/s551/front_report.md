# Street-front picture report: s551 (Malik Mahmud Ring Road)

## 1. Pins (`data/s551/pins.json`)
- **Left side:** 2 pins on continuous drive `l2/1` (`73–665 m`, 179 photos, `0.5 m` off the map) to remove a ~3–4 m systematic eastward shift across `350–570 m`:
  - `[393.0, 390.1]`: west edge of OSM way `893360876` (cream water-station pump building with ochre cornice).
  - `[556.5, 552.4]`: west edge of OSM way `893366577` (peach-beige healthcare building above Shar Hospital retaining wall).
  - Note on `front_strip.py`: piece `l3/1` (5 photos) yields `n_err = NaN`, bypassing `if n_err > 6:` and triggering a `shapely.errors.GEOSException`. Skipping non-finite `n_err` stitches the full 631 m left side cleanly (228 photos on the map).
- **Right side:** 3 pins on continuous drive `r2/0` (`52–654 m`, 180 photos, `1.4 m` off the map):
  - `[215.5, 216.0]`: sharp shared wall between beige curved `R16` and dark-glass `سولی دیزاین / Suli Design` (`R17`).
  - `[460.0, 466.5]`: sharp shared wall between teal-banded 3-storey `تەلاری شەهلا` (`R29`, NextNet / BoxLighT) and black-clad 3-storey `B-post` (`R30`).
  - `[569.5, 570.0]`: sharp shared wall between 2-storey terracotta-cornice house (`R34`) and projecting 3-storey modern tan house (`R35`).

## 2. Walls that look provisional or shifted in the outlines
- **`L4` (`144–174 m`) and `R21` (`282–348 m`):** both are 2026 buildings under construction post-dating Mapbox/Esri satellite imagery; back depths are provisional (`guess`). `R21` has 10 structural bays (~66 m wide), though perspective magnification against the `c ≈ 48 m` projection plane stretches/duplicates it wider in `right_210.jpg` and `right_280.jpg`.
- **`L2` (`HALGURD OIL`, `73–108 m`, `c = 70–104 m`):** set ~75 m back from the centerline, so perspective projects the canopy further east in `left_070.jpg` relative to the `c ≈ 40 m` average front plane.

## 3. Weak places & strip glitches
- **Right `13–66 m` (`right_000.jpg`):** severely degraded stretch — piece `r1/0` (`0–40 m`) stretches the curved-balcony building `R4` across `13–34 m` (pushing `R5` into `R7`'s box), then a parked black van + seam at `40–66 m` completely hides `پێشانگای زانا` (`R6`), `FARMAN BARBER` (`R7`), `پێشانگای کرمانج` (`R8`), `R10`, and part of `R11`. Raw front sheet `right_01.jpg` and `right_02.jpg` (`2026-07-15` / `2026-07-21`) show all of these fronts clearly.
- **Left `40–80 m` (`left_000.jpg`):** oblique angle across the wide divided junction with black sky cutout at top.
- **Left `108–115 m` (`left_070.jpg`):** red HALGURD OIL price totem is duplicated twice across a photo seam.
- **Left `268–300 m` (`left_210.jpg`, `left_280.jpg`):** dark windshield/dashboard reflection from `l3/0` completely obscures most of `L9` (`268–285 m`) and part of `L11` (`290–300 m`).
- **Right `250–272 m` & `310–318 m` (`right_210.jpg`, `right_280.jpg`):** repeated rear tower slices behind `R19`, 3× repeated west-corner slices of `R21`, and ~15–20 m duplicated middle bays of `R21` across the dark pillar seam.
- **Right `444–468 m` (`right_420.jpg`):** telecom mast behind `R29` appears twice (`444 m` and `454 m`), and `B-post` (`R30`) has a height-jump seam around `468 m`.
- **Right `518–532 m` (`right_490.jpg`):** passing vehicle roof crosses the lower edge along the wooded park.

## 4. Boxes not matched
- **`R6`, `R7`, `R8`, `R10` (`24–66 m`):** hidden/displaced in `right_000.jpg` by the `r1/0` stretch and parked black van (confirmed in `fronts/right_01.jpg` and `fronts/right_02.jpg`).
- All other 29 drawn outlines and all 5 visible OSM buildings match their fronts (`L12` Garden City gate arch is in `later` because it spans OSM streets `320113947`/`320113937`).

## 5. What wasn't done
- Did not modify `front_strip.py` in the repo (kept PR strictly to `data/s551/` files); used a temporary non-finite `n_err` guard outside the repo to skip the broken 5-photo `l3/1` piece when rendering the left strip.
