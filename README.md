# Slemani Shop Mapper: tools

These build the data behind https://rawazrauf.github.io/slemani_shop_mapper/ . The pages themselves are on the `main` branch and don't need anything here to run.

Setup: check out `main` next to this branch and link it: `ln -s ../slemani_shop_mapper shop_mapper`.

1. **Choose a road:** `city_scan.py`, then `plan_roads.py` (roads ranked by Mapillary's store signs) and `side_gaps.py` (signs no side-facing drive has filmed).
2. **Fetch:** `mly_inventory.py` (photos along the road), `mly_signs.py` (Mapillary's store signs), `fetch_osm.py`, `footprints.py`, `fetch_photos.py`, `seq_tail.py`; `look_up.py` for single photos.
3. **Street picture:** `reconstruct.py` (COLMAP) -> `facade_strip.py` (`facade.py`, `ortho.py`) -> `join_strips.py`.
4. **Shops:** label them in `walk/<road>_<side>.py`; `check_signs.py` and `check_signs_far.py` list store signs with no label yet.
5. **Pages:** `python3 build_strip.py road39_north west3d`, `python3 build_strip.py road39_south south3d`, `python3 buildings.py`, `python3 shops_into_buildings.py`. Without the big pictures in `strip/*.png` the picture on the site is kept as it is.
6. **Playbacks:** `playback_frames.py`, `playback.py`, `playback_match.py`, `playback_video.py`.

Steps that need the Mapillary token or the open web run in Actions on `main` ("Fetch data"), with the repository secret `MLY_TOKEN`; results are saved to this branch.

Road and shop data © OpenStreetMap contributors (ODbL). Photos and sign detections: Mapillary (CC BY-SA).

## Road 39 since 25 Dec 2026: buildings are going into OSM
Don't run `buildings.py` for this road any more, it would move walls that uploaded buildings share. After an upload: run the job "osm shops and streets" (it reads OSM directly into `data/osm_now.json`), then `python3 check_upload.py <changeset>`, `python3 settle.py`, `python3 shops_into_buildings.py` and `python3 drafts_geojson.py`. `settle.py` marks what OSM has, so the page shows it on every device.

### Notes on the buildings in OSM

The `note` tag says where a building is in words any mapper can use, for example “Building 3 between side streets 117-16 and 117-6, north side of Jamal Erfan street, counted from the west” (Rawaz, 25 Dec 2026). Block numbers stay on our own pages. The wording and the street names are in `osm_notes.py`; `settle.py` hands the page the “between …” part for each block, and `noteOf` in `buildings.html` puts the note together. A note somebody else wrote is never changed. `data/v3/in_osm.json` remembers which outline in OSM is which draft, so no tool depends on the wording. `python3 checks/note_places.py` tests every note against the street junctions in OSM and lists front-row buildings the count would miss. For a new road, add its street name and any named side streets to `osm_notes.py`.

## Mapbox background (25 Dec 2026)
`mapbox.js` on `main` is shared by both pages. It uses Mapbox's Static Tiles API with the satellite-v9 style, because the card-free trial has no Raster Tiles API. Rawaz pastes his own public token once per device; it stays in that browser and must never go into the repository or a chat. How far roofs lean in each picture is in `MBX.lean` (metres east and north for each floor), measured on Road 39. Measure it again for a new road.
