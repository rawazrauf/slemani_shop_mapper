"""Open building footprints along Road 39 (Overture Maps: OSM, Microsoft and others, each with its source), and all OSM buildings in the same box. Makes data/footprints_overture.geojson and data/osm_buildings.json."""
import collections, json, subprocess, urllib.parse, urllib.request, time
B = (45.3885, 35.5655, 45.4095, 35.5730)
print(subprocess.run(["overturemaps", "download", "--bbox=" + ",".join(map(str, B)), "-f", "geojson", "--type=building", "-o", "data/footprints_overture.geojson"], capture_output=True, text=True).stderr[-400:])
F = json.load(open("data/footprints_overture.geojson"))["features"]; print(len(F), "footprints", collections.Counter((f["properties"].get("sources") or [{}])[0].get("dataset") for f in F)); print(json.dumps(F[0])[:900] if F else "")
q = f'[out:json][timeout:120];(way["building"]({B[1]},{B[0]},{B[3]},{B[2]});relation["building"]({B[1]},{B[0]},{B[3]},{B[2]}););out meta geom;'
for h in ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass.kumi.systems/api/interpreter") * 2:
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(h, data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "slemani-shop-mapper (OSM user Rawaz)"}), timeout=180)); break
    except Exception as e: print(h, e); time.sleep(10)
json.dump(d, open("data/osm_buildings.json", "w"), ensure_ascii=False); print(len(d["elements"]), "OSM buildings")
