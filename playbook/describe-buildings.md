# Describe the buildings of a section (for Gemini or another AI)

Where it says `198`, use the number of your section. You don't draw anything: you say which buildings stand there, in order, and what they look like. Somebody else draws the outlines from your list.

**In:**
- `data/s198/fronts/left_01.jpg` ... and `right_01.jpg` ...: three places on a sheet, 20 m apart. Each place has a wide view from across the road, a nearer view of another day, and a view along the road for counting floors. In the view along the road, your place is about 30 m ahead, on whichever side the caption names or, if the car drives the other way, on the other side.
- **Direction:** on the left side the metres grow from left to right in the picture. On the right side they grow from right to left.
- `data/s198/read.json`: the shop names already read, by number. `data/s198/signs.json` says at how many metres each number is (`along`). In the photos a yellow box with a number is one of these signs. Thin white boxes are signs nobody has read yet.
- `data/s198/fronts.json`, part `in_osm`: buildings and side streets that OpenStreetMap already has, with their metres.

**Out:** `data/s198/buildings_read.json`, a list, first all of the left side, then all of the right side, both from 0 m upwards:

```json
[{"side": "left", "order": 1, "what": "building", "from_m": 0, "to_m": 20, "name": "", "kind": "commercial", "floors": 3, "floors_sure": false, "colour": "#b5b0a5", "osm_way": null, "shops": [], "extra": [], "photos": ["left_01"], "sure": false, "note": ""}]
```

- `what`: `building`, or `gap` for a side street, car park, building site, garden or empty plot. Say which in `note`. Every metre of the section belongs to one entry.
- **One building ends where the front changes:** another height, another material or colour, a visible joint. Two shops in one front are one building.
- `from_m`, `to_m`: as well as you can from the signs' metres and the side streets. 5 m wrong is fine; the order must be right.
- `name`: only if the building itself carries a name, such as a hotel or a shopping centre. A shop's name isn't the building's name.
- `kind`: `commercial`, `retail`, `hotel`, `apartments`, `residential`, `house`, `office`, `roof` (a canopy such as a petrol station), `construction` or `yes`.
- `floors`: count every row of windows, the ground floor included. A structure on the roof doesn't count. Use the view along the road and compare two photos. `floors_sure` is true only if two photos agree.
- `colour`: the main colour of the front as a hex value, taken in daylight, not in shade.
- `osm_way`: the number from `in_osm` if this building is already there, else null. Give it also if the shape there is rough; the next step judges the shapes. If one shape covers two buildings, give the number to the one it fits best, null to the other, and say so in `note`.
- `shops`: the numbers from `read.json` that are in this building. Use only the main entries (`same_as` is null).
- `extra`: shops you can read here that have no number: `{"name": "", "tag": "", "floor": "", "sure": false}`. The rules for names are in `playbook/read-signs.md`. Step 1 wrote the ones it saw into `note` in `read.json`, after `MISSED:`. Look for each of them and put it here.
- For a gap leave `kind`, `colour` and `name` empty, `floors` null.

Take one sheet at a time and save after each. Then walk each side once more from 0 m and look for buildings you skipped or listed twice.

**Check:** `python3 check_buildings.py s198` has to end with "the list is complete".
**Save:** as `next_step.py` says.

**Learned from section 291 (Gemini, 28 Dec 2026):** the order and most floors were right.
- **The metres of the signs can be 15 m off.** Before you give a building its `osm_way`, compare the neighbours, the gaps and the side streets too, not only the metres. The tall tower got the outline of the low building next to it.
- **Two fronts of different height are two buildings,** also if both are small. A house behind a kiosk counts too.
- **Whole blocks only (Rawaz, 30 Dec 2026).** The section's line reaches the next side street at both ends, as far as OSM knows the streets. So go on to the corner building on both sides of the road and end each side at a side street, up to 30 m past the end of the line (or down to -30 before its start). Does the block go on further than that? Then stop there, and say so in the last note and in `stuck.md`: "the block goes on". There are no photos and no grid further out. A mapper has to be able to count the buildings from a side street.
- **Count from both ends of the block** and find one roof on the satellite picture that can't be mistaken (solar panels, a big white roof) near each end. In section 291 six buildings were named one too far, because the section stopped before the corner.
- **A building past the ends of the section** belongs in the list if one of our signs is on it. Give it metres below 0 (down to -30) or past the end, or its shops fall between two sections.
- Count floors on the photo that shows the whole front, also an old one. In a building shell, count the openings between the slabs.
