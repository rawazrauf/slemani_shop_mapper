# Slemani Shop Mapper

Page: https://rawazrauf.github.io/slemani_shop_mapper/

![Left: Blue Oasis and its neighbours in a street photo on Mapillary. Right: the same shop in Slemani Shop Mapper, with its name in English and Kurdish, floor and phone number.](docs/mapillary-to-osm.jpg)

[Open this street photo on Mapillary](https://www.mapillary.com/app/?pKey=1159543545733801&focus=photo&lat=35.570129651108&lng=45.396294631641&z=17)

**From a street photo to a checked shop in OpenStreetMap**

1. Drive past with a camera and upload the photos to Mapillary.
2. Each shop comes up with the photo of its sign and a suggested name, type and floor. Compare it with the photos from other dates, correct what's wrong, and tick it.
3. Upload the ticked shops to OpenStreetMap under your own account.

![A stitched picture of the street with a label on every shop. Below it, the same shops as numbered pins on the satellite picture, next to the list to tick.](docs/street-picture.jpg)

**The whole street, one block at a time**

The street photos are joined into one long picture. Every shop on it has a number, and the same number marks its pin on the map and its line in the list. A shop that was missed can be added with a tap.

<sub>[Street photo](https://www.mapillary.com/app/?pKey=1159543545733801&focus=photo&lat=35.570129651108&lng=45.396294631641&z=17) by rawaz85 on Mapillary, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Mapillary's map and the building outlines: data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Satellite picture © Mapbox © Maxar.</sub>

## Nine days, before and after

![Before and after maps of Jamal Erfan Street and Malik Mahmud Ring Road. On 23 December 2026 few buildings along them are mapped; on 1 January 2027 new buildings and shops line the finished parts.](docs/before-and-after.jpg)

Jamal Erfan Street and Malik Mahmud Ring Road in OpenStreetMap, 23 December 2026 against 1 January 2027: 255 new buildings, 438 new shops and other places, and 58 updated ones, in 56 changesets.

<sub>Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the ODbL.</sub>

## The first street is on the map

![OpenStreetMap on 27 December 2026: Jamal Erfan Street with its buildings side by side and a symbol for every shop, on both sides of the road.](docs/road-39-on-osm.jpg)

Jamal Erfan Street (39) in OpenStreetMap on 27 December 2026: its buildings on both sides, and 305 shops and other places with their address. The picture shows the middle part. [See it on the live map](https://www.openstreetmap.org/#map=18/35.56990/45.39675).

<sub>Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), data under the ODbL.</sub>

## The second section is done too

![The claim map on 31 December 2026: section 198 of Malik Mahmud Ring Road, marked as done. The map beneath shows its buildings side by side, with symbols and names for its shops, motels and workshops.](docs/section-198-on-osm.jpg)

Section 198 of Malik Mahmud Ring Road, at Galawezh, on 31 December 2026: 37 buildings and 68 shops and other places, on both sides of the road. OpenStreetMap's own map now shows them. [See it on the live map](https://www.openstreetmap.org/#map=18/35.57930/45.39850), [open its page](https://rawazrauf.github.io/slemani_shop_mapper/section.html?s=s198), or [download the data and photos](https://github.com/rawazrauf/slemani_shop_mapper/releases/tag/section-198).

Sections 291 and 588 followed. [See the progress of every section](CONTRIBUTING.md#progress).

<sub>Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), data under the ODbL.</sub>

## How it works

One long street picture per side of a road, made from a side-facing drive and pinned to the map with the side streets. COLMAP solves where each photo was taken, the photos are projected onto the building fronts, and max-flow seams (after Agarwala et al. 2006, "Photographing long scenes with multi-viewpoint panoramas") and OpenCV's multi-band blending join them, keeping signs whole. Every shop is labelled on it. Check a block, fix what is wrong, tick it, and upload the ticked shops to OpenStreetMap in one changeset under your own account.

- `index.html`: the home page: everything that still has to be done, read from OSM each time, so finished things drop off. `sections/index.json` lists the sections, `sections/<section>/todo.json` and `todo.json` what has to be put right by hand.
- `road.html`: Jamal Erfan Street (Leaflet, no build step, hosted on GitHub Pages).
- `data.json` and `strip/`: the north side (shops, blocks, side streets, shop types, street picture). `south/`: the same for the south side. `photos/`: single photos from several drives, shared by both sides. The pictures are made from Mapillary photos by rawaz85, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), the single photos named by Mapillary ID.

Before uploading, the page reads OSM again. A shop that already seems to be mapped is held back. Updating an existing point keeps its other tags, its Kurdish name and its type. Work in progress is kept in the browser on the device you use. The page has its own OSM app (OAuth 2 with PKCE, only the "modify the map" permission) and its own login; nothing is shared with other projects.

## Which streets can be mapped next

![Map of Slemani with its streets coloured by how well they are filmed on Mapillary: ready, usable or not enough.](docs/eligibility-map.png)

A street is ready when Mapillary has daylight photos of both sides and of the view ahead from at least two different days, and is still being filmed. Usable means at least one day. The map only counts photos: it can't see roadworks, glare or a parked bus.

## Help map Slemani

| Role | What you do | Suits you if |
|---|---|---|
| **1. Street photographer** | Drive along shop streets with a phone or a dashcam with GPS, and share the photos on Mapillary. Without photos, a street can't be mapped | you often drive in Slemani |
| **2. Preparer** | Get a street ready with an AI assistant: building outlines, and shop names read from photos | you're good with AI tools |
| **3. Mapper** | Decide what is right, correct it, and put it into OpenStreetMap under your own account | you're an experienced OpenStreetMap mapper |
| **4. Street checker** | Walk a mapped street and photograph each shop with the free app Fotoshi | you have a phone |

Street photographers can start on any red or amber street of the [claim map](https://rawazrauf.github.io/slemani_shop_mapper/claim.html), and street checkers on Jamal Erfan Street. Preparers can claim a blue or amber section there. Mappers can ask for a trial block. **[How each role works](CONTRIBUTING.md)**

## Licence

The code is under the [MIT licence](LICENSE). The street photos and the pictures made from them are CC BY-SA 4.0 (Mapillary contributors), and the map data is ODbL (© OpenStreetMap contributors).
