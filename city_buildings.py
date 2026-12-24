"""All buildings and shops of Slemani, to choose the next road: OSM buildings and shop-like points (Overpass) and open footprints (Overture: OSM, Microsoft...).
Makes data/city_buildings.json.gz: {"osm": [[id, tags, ring]], "poi": [[type, id, lon, lat, tags]], "open": [[source, height, floors, ring]]}."""
import collections, gzip, json, subprocess, time, urllib.parse, urllib.request
W, S, E, N = 45.30, 35.50, 45.52, 35.62; BB = f"({S},{W},{N},{E})"


def overpass(q):
    for h in ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass.kumi.systems/api/interpreter") * 3:
        try: return json.load(urllib.request.urlopen(urllib.request.Request(h, data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "slemani-shop-mapper (OSM user Rawaz)"}), timeout=300))["elements"]
        except Exception as e: print(h, type(e).__name__); time.sleep(15)
    raise SystemExit("Overpass is not answering; nothing saved")


r5 = lambda L: [[round(x, 6), round(y, 6)] for x, y in L]
B = overpass(f'[out:json][timeout:280];way["building"]{BB};out tags geom;'); osm = [[b["id"], b["tags"], r5([(p["lon"], p["lat"]) for p in b["geometry"]])] for b in B if b.get("geometry")]
P = overpass(f'[out:json][timeout:280];(nwr["shop"]{BB};nwr["amenity"]{BB};nwr["office"]{BB};nwr["craft"]{BB};nwr["healthcare"]{BB};nwr["tourism"]{BB};nwr["leisure"]{BB};);out tags center;')
poi = [[p["type"], p["id"], p.get("lon") or p["center"]["lon"], p.get("lat") or p["center"]["lat"], p["tags"]] for p in P if "lon" in p or "center" in p]
print(subprocess.run(["overturemaps", "download", f"--bbox={W},{S},{E},{N}", "-f", "geojson", "--type=building", "-o", "/tmp/open.geojson"], capture_output=True, text=True).stderr[-300:])
F = json.load(open("/tmp/open.geojson"))["features"]; op = []
for f in F:
    g, p = f["geometry"], f["properties"]; ring = (g["coordinates"] if g["type"] == "Polygon" else g["coordinates"][0])[0]
    op.append([(p.get("sources") or [{}])[0].get("dataset"), p.get("height"), p.get("num_floors"), r5(ring)])
json.dump({"osm": osm, "poi": poi, "open": op}, gzip.open("data/city_buildings.json.gz", "wt"), ensure_ascii=False, separators=(",", ":"))
print(len(osm), "OSM buildings;", len(poi), "OSM shops and services;", len(op), "open footprints", collections.Counter(o[0] for o in op))
