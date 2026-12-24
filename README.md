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
