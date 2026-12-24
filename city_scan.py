"""Everything needed to choose the next road, for the whole of Slemani, from Mapillary's map tiles and OSM. Needs MLY_TOKEN (never written out).
Makes data/city_store_signs.json (Mapillary's store signs), data/city_road_tags.json (OSM roads) and /tmp/city_images.json (every photo; too big to keep).
Then run plan_roads.py (roads ranked by store signs) and side_gaps.py (signs no side-facing drive has filmed)."""
import concurrent.futures as cf, json, math, os, time, urllib.parse, urllib.request
import mapbox_vector_tile as mvt
T = os.environ["MLY_TOKEN"]


def raw(u, data=None, tries=5):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, data=data, headers={"User-Agent": "slemani-shop-mapper (OSM user Rawaz)"}), timeout=180).read()
        except Exception as e: print("retry", type(e).__name__, getattr(e, "code", "")); time.sleep(3 * 2 ** k)   # never print the address: it holds the token
    return None


def tile(lo, la, z=14): n = 2 ** z; return int((lo + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n)
def ll(x, y, p, ext, z=14): n = 2 ** z; fx, fy = x + p[0] / ext, y + 1 - p[1] / ext; return round(fx / n * 360 - 180, 6), round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * fy / n)))), 6)


x0, y1 = tile(45.30, 35.50); x1, y0 = tile(45.52, 35.62); XY = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]; bad = 0


def layer(name, key):
    global bad
    get = lambda a: (a, raw(f"https://tiles.mapillary.com/maps/vtp/{name}/2/14/{a[0]}/{a[1]}?access_token={T}"))
    with cf.ThreadPoolExecutor(8) as ex:
        for a, r in ex.map(get, XY):
            if r is None: bad += 1; continue
            L = (mvt.decode(r) if r else {}).get(key) or {}
            for f in L.get("features", []): yield ll(*a, f["geometry"]["coordinates"], L["extent"]), f["properties"]


signs = [[*c, p.get("first_seen_at"), p.get("last_seen_at")] for c, p in layer("mly_map_feature_point", "point") if p["value"] == "object--sign--store"]
images = [[*c, str(p.get("creator_id")), p.get("captured_at"), p.get("compass_angle"), p.get("sequence_id"), p.get("quality_score")] for c, p in layer("mly1_computed_public", "image")]
if bad or not signs or not images: raise SystemExit(f"{bad} tiles missing, {len(signs)} signs, {len(images)} photos: nothing saved")
q = '[out:json][timeout:170];(way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service)(_link)?$"](35.50,45.30,35.62,45.52););out tags geom;'
for h in ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
    r = raw(h, urllib.parse.urlencode({"data": q}).encode(), 2)
    if r: break
E = json.loads(r)["elements"]; keep = ("highway", "name", "name:en", "ref", "oneway", "junction", "access")
json.dump(signs, open("data/city_store_signs.json", "w")); json.dump(images, open("/tmp/city_images.json", "w"))
json.dump([{"id": e["id"], "t": {k: e["tags"][k] for k in keep if k in e["tags"]}, "g": [[p["lon"], p["lat"]] for p in e["geometry"]]} for e in E], open("data/city_road_tags.json", "w"), ensure_ascii=False)
print(len(signs), "store signs;", len(images), "photos;", len(E), "roads")
