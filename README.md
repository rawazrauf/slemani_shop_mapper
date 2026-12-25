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

## How it works

One long street picture per side of a road, made from a side-facing drive and pinned to the map with the side streets. COLMAP solves where each photo was taken, the photos are projected onto the building fronts, and max-flow seams (after Agarwala et al. 2006, "Photographing long scenes with multi-viewpoint panoramas") and OpenCV's multi-band blending join them, keeping signs whole. Every shop is labelled on it. Check a block, fix what is wrong, tick it, and upload the ticked shops to OpenStreetMap in one changeset under your own account.

- `index.html`: the page (Leaflet, no build step, hosted on GitHub Pages).
- `data.json` and `strip/`: the north side (shops, blocks, side streets, shop types, street picture). `south/`: the same for the south side. `photos/`: single photos from several drives, shared by both sides. The pictures are made from Mapillary photos by rawaz85, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), the single photos named by Mapillary ID.

Before uploading, the page reads OSM again. A shop that already seems to be mapped is held back. Updating an existing point keeps its other tags, its Kurdish name and its type. Work in progress is kept in the browser on the device you use. The page has its own OSM app (OAuth 2 with PKCE, only the "modify the map" permission) and its own login; nothing is shared with other projects.
