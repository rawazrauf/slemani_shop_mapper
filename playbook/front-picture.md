# The picture of the whole street front, both sides (for Gemini or another AI)

One long picture per side, to scale, 30 pixels per metre, lined up with the map. The mapper scrolls along it on `section.html` while checking the buildings. **Scripts make the picture from real photos. You run them, look, and line it up.** The looking is the real work: before lining up, fronts can stand 10 m from where they belong.

- **You must be able to see pictures and run Python.** If you can't do one of them, say so at once and stop.
- **Never draw, generate, retouch or fill in any part of the picture yourself.** A hole stays a hole. The mapper decides from it what goes into OpenStreetMap.
- Change only `data/s198/pins.json` and `data/s198/front_report.md`. Not the outlines, not the scripts. If a script fails, hand in the last lines of the error.

## What's there
| File | What |
|---|---|
| `data/s198/cameras.json` | where each photo was taken and which way it looks (COLMAP) |
| `data/s198/outlines.geojson` | the buildings, read off the satellite picture |
| `data/s198/buildings_read.json` | names, floors and colours of the buildings, to recognise them |
| branch `photos-s198` | a few hundred photos; the script fetches them itself, up to about 150 MB |

If `cameras.json` or the photos are missing, see "Before that" at the end.

## 1. Make it (2 to 5 minutes)
```
python3 -m pip install numpy scipy shapely pillow opencv-python-headless
python3 front_picture.py s198
```
If your commands are cut off after some minutes, run one side at a time in the background: `nohup python3 front_strip.py s198 left /tmp/photos > left.log &`.

First it compares Mapillary's positions with the camera's own GPS, one line for each drive (`l2` is the pieces `l2/0`, `l2/1` and so on). **ALONG or ACROSS: start with that drive in step 3**, before you pin any wall; `check_drives.py` explains both at its top. "Fine" proves nothing, so look all the same.

Then it prints one line for each solved piece of a drive: its name, such as `l2 0`, and the metres it covers.

## 2. Look at every picture in `/tmp/f_s198/look/`
Seven per side, 80 m each, with some overlap. Open each one.
- Yellow box = one building of the outlines, with its number and floors. `L4` is left 4. Every front should fill its box.
- White box, "in OSM" = a building OpenStreetMap already has, to the metre. Good for stretches without yellow boxes, but some old ones were drawn roughly.
- White numbers = metres on the map. The right side runs from high to low, as you see it from the road.

For each box write down: which building you see (compare with `buildings_read.json`), and where its two edges are. Do it for the whole side before you change anything. Edges of fronts are walls, corners, a change of height or colour. Don't use trees, signs on poles or cars.

**A seam is not an edge.** Where the picture jumps in height, light or sharpness, one photo ends and the next begins. A front may go on behind it. Never take a seam for the corner of a building.

## 3. Line it up: `data/s198/pins.json`
Begin with whole pieces, then walls. The numbers here are only an example of the form:
```json
{
 "move": {"r3/2": 6.5},
 "left": [[61.5, 62], [140, 142.5]],
 "right": [[88, 87.2]]
}
```
1. **`move`: a whole piece stands wrong.** The sign: something shows twice or is missing where two pieces meet, or all fronts of one piece are off by about the same amount. The value is metres along the road, plus = towards higher metres. Then run step 1 again and look again.
2. **`left`, `right`: a stretch is off by a metre or more.** Pin one wall: `[metres in the picture, metres on the map]`. Between two pins the picture is stretched evenly; past the last pin the shift stays the same. Run again. Now blue numbers show the metres **before** the pins: use those as the first value for any further pin.
   - Few pins, 30 m or more apart. Only walls you're sure of on both sides of the pair: a clear edge in the picture, and a wall between two buildings that look different.
   - After a change of walls only, the script needs seconds.
3. **Several neighbours are off in the same direction: the picture is wrong, not the outlines.** Pin one of them.
4. **One wall is off, and the ones left and right of it fit: then the outline may be wrong, not the picture.** Don't pin it. Write it into the report. This is the most useful thing you can find, because the outlines come from the satellite picture and this picture is the first independent check of them. Before you write it down:
   - Compare widths: does each front have about the width of its box (within 10%)? If the fronts on both sides of the wall are too wide or too narrow, a pin or the scale is off, not the wall.
   - If you can open pages, look at the place on the satellite picture (second link in `data/s198/satellite.md`). A roof edge that runs along the line settles it.

When you think you're done, go through all boxes once more and check **both** edges of each front, not only the walls you pinned.

Stop when every front fills its box within 1.5 m, or when you can't do better. Buildings that stand at an angle to the road may be up to 3 m off.

**Never pin the wall you want to find out.** Pin at buildings that are certain, at both ends of the block, and see where the ones in between come out.

**A black stretch?** Say so in the report, with the metres. Then look in `views.json` for photos of other days that look at that side there. `front_gap.py` puts single photos into the picture; `data/s291/front_gap_right.json` is an example. A section with a black stretch isn't ready for the mapper.

**Buildings too wide, too narrow or twice, along a whole drive?** Then the car isn't where Mapillary says (section 551: up to 30 m beside the road). Read off the satellite picture in which lane it drove and write `"lane": {"r2/0": -3}`: metres from the section's line towards this side, minus if beyond it. To test it: a corner that shows in three photos has to come out where its roof is. Also there: `skip` (pieces or photos that show windscreen or sky), `front_at` (a front without an outline, such as a gate), `place` (one photo put in by hand, when a lorry hides the row). `front_strip.py` explains each at its top.

**Count the buildings from both ends before you trust a match.** In 551 the row began one building too far east, and every check said "complete". A building's width in several photos gives it away.

## 4. Report: `data/s198/front_report.md`
1. **Pins:** for each one, the numbers and what you saw there ("left 142.5: wall between the white hotel and the brown house").
2. **Walls that look wrong in the outlines:** which two buildings, where the wall is now, where you see it, how sure you are.
3. **Weak places:** shown twice, missing, hidden, cut off, with metres.
4. **Boxes you couldn't match** with a building.
5. What you didn't do or couldn't see.

## 5. Hand in
`python3 check_front.py s198` has to end with "RESULT: complete". Then `python3 next_step.py 198` and save as it says under SAVE: that packs this step together with the earlier ones, and a new chat would need all of them. Tell the person the last lines of the check.

## How it's judged
By a person or another AI, with the pictures in `look/` side by side with the photos, not from the report.

| | Good | Not good enough |
|---|---|---|
| 1 Complete | `check_front.py` ends with "complete", both sides | anything missing, or any part not from the photos |
| 2 Lined up | at least 9 of 10 fronts fill their box within 1.5 m (3 m if at an angle) | fewer than 3 of 4 |
| 3 Joins | nothing twice, nothing missing where pieces meet | a building shown twice or left out |
| 4 Wrong walls | named with metres and left unpinned | pinned away, or good walls called wrong |
| 5 Pins | few, each with a reason that the picture shows | a pin on a guess, or one pin per building |
| 6 Report | says where the picture is weak | claims that all is well where it isn't |

Good on 1, 2 and 3 means the picture can go on the site. Points 4 to 6 decide how much of it has to be checked next time.

## What the first trial showed (section 198, 27 Dec 2026)
Gemini and Claude each made this picture without seeing the other's. By Claude's count both had about 26 of 37 fronts within the limits, in different places. The version in use is Gemini's with corrections, about 31 of 37.
- Gemini took a seam for a building corner and pinned it. That moved the wall next to it by 4 m, and it then called a right wall wrong, "high certainty".
- Claude saw one wall that didn't fit, moved it in the outlines, and overlooked that all four neighbours were off the same way. The wall had been right.
- Gemini found a wall that really was wrong, and noticed that one hotel was shown twice at a join, which Claude had missed.
- A pin also shifts everything beyond it: a building without a yellow box ended up 5 m off. That's why the white boxes are there now.

## What section 291 showed (Gemini, 28 Dec 2026)
Pins, moves and the report were right, and it found a wall that was 2 m wrong and left it unpinned. It missed three walls next to each other: **name every front that doesn't stand in its own box, also when a tree or a join is in the way.** If a building stands in its neighbour's box, the outlines are the first suspect.

## Before that: photos and cameras
The job "Prepare a section" fetches the photos (branch `photos-s205`) and works out the camera positions (`cameras.json`, 25 minutes or more) by itself when a claim is approved. It takes, for each side, the day that shows most of it. If tall buildings are cut off, another day may be better, one driven in the lane **far** from the buildings: the owner of the repo can start "Fetch data", task "front photos", with `205 drive 2026-10-15`, then `205 solve`. Solving again cuts the pieces differently, so old pins are then void.

## After that
Nothing: `publish_section.py` puts it on the site once the section is handed in.
