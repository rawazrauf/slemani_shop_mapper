# Draw the buildings of a section (for Gemini or another AI)

Where it says `s198`, use your section. **You don't place corners and you don't draw. You read numbers off a satellite picture with a metre grid on it, and a script draws.** No token or key is needed: the picture is the Mapbox layer that OpenStreetMap's editor iD offers to mappers.

## Before you start
You need a browser that shows you pictures of a page. Open the first link in `data/s198/satellite.md` and close the welcome window. You should see roofs with a pink grid and labels like `R120/40`.
- **Can't open it, or see no picture?** Say so and stop. Name the links you still need. The person gives you a screenshot of each, and you go on from those.
- **Your browser may stop after a few pages** (Gemini's did after 4 on 27 Dec 2026). So save `outline.json` after every view, and hand in what you have.
- **For the person taking screenshots:** a phone screen is too small, it shows about a third of a view. Use a computer or a tablet held sideways, hide the sidebar, and check that the labels at both ends can be read. Give them to the AI directly; never put them in the repo, because the picture belongs to Mapbox.
- Never draw, save or log in in that editor.

## The grid
`R120/40` means: right side, 120 m along the section (**s**), 40 m away from the road's line (**c**). Lines are 10 m apart. Read to about 1 m by estimating between two lines. On a sloping edge read s and c at both ends.

The grid starts 30 m before the section and ends 30 m after it: `L-20/40` is 20 m before its start.

**A building that isn't on the satellite picture** (empty ground there, a building in the photos): the photos are newer. Take its walls from its neighbours and the photos, give it the depth of the row, and put its number in `guess`.

## In and out
- **In:** `data/s198/buildings_read.json` (which buildings, in which order, with floors), the photos in `data/s198/fronts/`, the links in `data/s198/satellite.md`.
- **Out:** `data/s198/outline.json`. `next_step.py` begins it (or `python3 outline_start.py s198`): the rows and the side streets are in, `null` and `[]` are what you fill in. A finished example, of another section: `data/s291/outline.json`. Check `street` and the words in `between`: they go into OSM as a note. Change nothing else, except where you can see that a front or back line is wrong; then say so in `note`.

| Field | What it is |
|---|---|
| `blocks` | A row of attached buildings. `buildings` are their `order` numbers |
| `front`, `back` | The row's edge at the road and its edge behind, as `[s, c]` points on the roofs |
| `walls` | One more than there are buildings: start, every shared wall, end. A number is s. For a slanting wall give `[s at the front, s at the back]` |
| `backs`, `fronts` | Only for a building whose back or front isn't on the row's line: its number and its c, or `[c at its first wall, c at its second]`. Neighbours of different depth make a step, never a slanting front |
| `own` | A building that stands alone or at an angle: its corners as `[s, c]`, in order around it |
| `guess` | Per side, the numbers of buildings with a wall or depth you guessed. The mapper looks at those first |
| `street`, `words`, `between` | The street's name in OSM, how its sides are called, and for each group of buildings which side streets it stands between, as OSM names them. The script writes the location note from it |
| `reshape` | The buildings OSM has already. Say for each whether its shape there is good enough: see "Judge the shapes OSM has" |
| `remarks`, `open` | What the mapper should know, in plain words: per building (`L6`), and for the whole section |
| `wrong_osm` | Numbers of OSM outlines or streets that plainly lie in the wrong place (say why in `open`). They no longer count as an overlap; the mapper moves them first |
| `later` | Buildings the mapper decides about, with the reason |
| `lean` | Metres east and north, per floor, from a roof to its walls. The script uses it; you read roofs only |

## Read a block
1. **Match first, measure second.** Trust the list for the order, **not for its metres**: at the far end of section 198 they are up to 18 m off. Find something you can't mistake (a side street, a big white roof, a lone house) in both the photo and the satellite picture, and count buildings from there.
2. A shared wall shows as a straight line from front to back: a parapet, a dark gap, a change of roof colour or height. A tall building throws a long shadow over the road, a low one hardly any; that tells them apart.
3. At a wall between a tall and a low building, read the edge of the **tall** roof. If you can see a strip of its side wall, that strip isn't roof.
4. Can't see a wall? Compare the widths in the photos, divide the space, and say in `note` which walls are guesses. Don't make up certainty.
5. **Test every wall by asking what it cuts through.** A wall never runs through a white roof, a water tank or a row of solar panels. In the first trial (27 Dec 2026) four walls were the list's metres instead of readings, and one of them ran through the middle of a white roof.
6. A satellite picture can be older than the photos. If something has been built or pulled down since, the photos win; say so in `note`.

## Judge the shapes OSM has
A building with an `osm_way` gets no outline from us, so a rough shape in OSM would simply stay. `outline_start.py` lists these buildings under `reshape`. For each one open its `look` link, which shows OSM's buildings on the satellite picture, compare with the street photos, and set `fits`:
- `true`: one shape for one building, and its walls follow the building to about 2 m.
- `false`: anything else. Say in `why`, in one or two plain sentences for the mapper, what is wrong and what to do. Typical cases:
  - one shape covers two or more buildings ("It joins Hotel Azadi and Motel Hawler. Cut it down to the hotel, 74 to 92 m.");
  - a part of the building is missing, such as a tower on a podium, or lies in the wrong place;
  - it's a rough box, much too big or small, turned, or beside its building;
  - the building was pulled down or rebuilt.

**The whole shape may look shifted without being wrong.** OSM's outlines show the ground, the picture shows the roof, moved by `lean` for every floor. Take that off before you judge a tall building.
Can't see it well enough? `false`, and begin `why` with "Not sure:". Never draw a second outline on top of OSM's shape, and never edit there. The mapper gets every `false` as "Reshape this one" on the home page. If a building next to it is new and has to be drawn where the rough shape lies, draw it, and put the way into `wrong_osm` too.
An `outline.json` without `reshape` is from before 2 January 2027: leave it so.

## Check
`python3 draw_outlines.py s198`
- `TO DO`: not read yet. `WRONG`: must be repaired (overlaps, inside a street). `LOOK`: may be right, look again. Where the satellite picture disagrees with the list's metres, `LOOK` is expected.
- Go on until the last line says "the outlines are complete". Don't move a wall just to silence a message; if you can't solve it, leave it and say so.

**Save** as `next_step.py` says, and tell the person the script's output and the walls you guessed. That check can't see whether a wall is in the right place, so a person or another AI then lays `outlines_roofs.geojson` over the satellite picture (second link in `satellite.md`) and compares.

## `lean`, once per section
Find a tall building whose side wall shows as a strip beside its roof, measure the strip in metres east and north, divide by the floors. From the roof to the foot of the wall: `[0.42, 0.0]` means 0.42 m east per floor. It differs from place to place (Road 39: 1.6 m east; section 198: 0.4 m east). No such wall? Then `[0.5, 0.0]`, and say in `lean_note` that it's a guess.

## The links in `satellite.md`
They come with the section. The links "outlines" show your drawing only once it's on GitHub. In a person's own copy, run `python3 grid.py s198` once: it writes `satellite_own.md`, with links to that copy. iD loads a new layer only on a fresh page: open the link in a new tab.

**Learned from section 291 (Gemini, 28 Dec 2026):** 17 of 26 outlines needed no change, and it found two streets that OSM has 4 to 5 m beside their asphalt. What needed repair: in a row with slanting walls all three back edges ran across the neighbours' roofs, and the front was 2.5 m too far back. **Before you hand in, compare all four edges of every roof, not only the shared walls,** most of all where the walls slant.
- **A light strip beside a tall roof is its side wall, not roof.** Read the wall at the edge of the roof, before the strip. The street picture showed this for four walls that had looked right, up to 5 m off. The strip is also the way to measure `lean`: its width divided by the floors by which the building is taller than its neighbour.
