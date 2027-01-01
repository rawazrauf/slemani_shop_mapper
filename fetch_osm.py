#!/usr/bin/env python3
"""Download OSM buildings and existing POIs within 80 m of Road 39 (Overpass), and everything along the road straight from OSM.
Overpass can be hours behind, so to check an upload use data/osm_now.json, which comes from OSM's own API."""
import collections, json, os, re, sys, urllib.parse, urllib.request
BOX = "45.3915,35.5650,45.4085,35.5720"
# For a new road, first of all: everything OSM has around it (buildings, streets, walls, parks, power lines, points, relations), nothing left out.
#   BOX="west south east north" SEQ=<road name> python3 fetch_osm.py   -> data/around_<road name>.json
if os.environ.get("BOX", "").strip():
    b = [float(x) for x in re.split(r"[ ,]+", os.environ["BOX"].strip())]; name = re.sub(r"[^a-z0-9_]", "", os.environ.get("SEQ", "").lower()) or "road"
    if len(b) != 4 or not (b[0] < b[2] and b[1] < b[3]): sys.exit("The box must be: west south east north")
    r = urllib.request.Request("https://api.openstreetmap.org/api/0.6/map.json?bbox=" + ",".join(map(str, b)), headers={"User-Agent": "slemani-shop-mapper (OSM mapping, github.com/rawazrauf)"})
    E = json.load(urllib.request.urlopen(r, timeout=120))["elements"]; json.dump(E, open(f"data/around_{name}.json", "w"), separators=(",", ":"), ensure_ascii=False)
    os.makedirs(f"data/{name}", exist_ok=True); P = {e["id"]: e for e in E if e["type"] == "node"}; W = [e for e in E if e["type"] == "way"]; t = lambda e: e.get("tags") or {}
    keep = {"building", "shop", "amenity", "office", "leisure", "healthcare", "craft", "tourism"}; put = lambda n, x: json.dump(x, open(f"data/{name}/{n}", "w"), separators=(",", ":"), ensure_ascii=False)
    pts = lambda L: {n for w in L for n in w["nodes"]}; geo = lambda w: dict(w, geometry=[{"lat": P[n]["lat"], "lon": P[n]["lon"]} for n in w["nodes"] if n in P])
    L = [w for w in W if not t(w).get("building")]; u = pts(L); put("osm_lines.json", L + [e for i, e in P.items() if i in u])                   # the same files as Road 39 has, for road.py
    F = [w for w in W if keep & set(t(w))]; u = pts(F); put("osm_now.json", F + [e for i, e in P.items() if i in u or keep & set(t(e))])
    put("osm_streets.json", {"elements": [geo(w) for w in W if "highway" in t(w)]}); put("osm_area.json", {"elements": [geo(w) for w in F] + [e for e in P.values() if keep & set(t(e))]})
    c = collections.Counter(f"{e['type']} {k}" for e in E for k in (e.get("tags") or {}) if k in ("building", "highway", "shop", "amenity", "office", "barrier", "power", "leisure", "landuse", "natural", "man_made", "boundary", "waterway", "healthcare", "tourism"))
    if re.fullmatch(r"s\d{3}", name):                          # what the mapper left out stands in the tags of our changesets: for sync_left_out.py
        try:
            C, end = {}, "2100-01-01T00:00:00Z"
            for _ in range(5):                                  # OSM gives the newest 100 at a time
                q = urllib.request.Request(f"https://api.openstreetmap.org/api/0.6/changesets.json?limit=100&bbox={','.join(map(str, b))}&time=2027-01-01T00:00:00Z,{end}", headers={"User-Agent": "slemani-shop-mapper (OSM mapping, github.com/rawazrauf)"})
                R = json.load(urllib.request.urlopen(q, timeout=60))["changesets"]; C.update({c["id"]: c for c in R})
                if len(R) < 100: break
                end = min(c["created_at"] for c in R)
            put("left_out.json", [{"id": c["id"], "user": c.get("user", ""), "at": c["created_at"], "tags": c["tags"]} for c in C.values() if any(k.startswith("left_out:") for k in c.get("tags") or {})]); print(len(C), "changesets looked at")
        except Exception as e: print("Left-out lists not read:", type(e).__name__, e)
    print(f"data/around_{name}.json:", len(E), "things in OSM;", dict(c.most_common())); sys.exit()
req = urllib.request.Request("https://api.openstreetmap.org/api/0.6/map.json?bbox=" + BOX, headers={"User-Agent": "slemani-shop-mapper (OSM mapping, github.com/rawazrauf)"})
with urllib.request.urlopen(req, timeout=120) as r:
    now = json.load(r)["elements"]
lines = [e for e in now if e["type"] == "way" and not (e.get("tags") or {}).get("building")]; ln = {n for w in lines for n in w["nodes"]}   # streets, boundaries and areas, with their points: needed before a point of theirs is moved
json.dump(lines + [e for e in now if e["type"] == "node" and e["id"] in ln], open("data/osm_lines.json", "w"), separators=(",", ":"), ensure_ascii=False)
keep = {"building", "shop", "amenity", "office", "leisure", "healthcare", "craft", "tourism"}
ways = [e for e in now if e["type"] == "way" and keep & set(e.get("tags", {}))]; used = {n for w in ways for n in w["nodes"]}
now = ways + [e for e in now if e["type"] == "node" and (e["id"] in used or keep & set(e.get("tags", {})))]
json.dump(now, open("data/osm_now.json", "w"), separators=(",", ":"), ensure_ascii=False); print("OSM now:", len(ways), "outlines")
ids = "462555096,1138708424"
q = f"""[out:json][timeout:120];
way(id:{ids})->.road;
(
  way(around.road:80)["building"];
  relation(around.road:80)["building"];
  nwr(around.road:80)["shop"];
  nwr(around.road:80)["amenity"];
  nwr(around.road:80)["office"];
  nwr(around.road:80)["tourism"];
  nwr(around.road:80)["leisure"];
  nwr(around.road:80)["healthcare"];
  nwr(around.road:80)["craft"];
);
out body geom;"""
# side streets: the fixed reference points for the street strip
q2 = f"""[out:json][timeout:120];way(id:{ids})->.road;way(around.road:25)["highway"];out body geom;"""
import time
urls = ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
        "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.kumi.systems/api/interpreter")


def ask(q):
    for url in urls * 3:
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "slemani-shop-mapper (OSM mapping, github.com/rawazrauf)"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except Exception as e:
            print(url, e)
            time.sleep(15)
    raise SystemExit("All Overpass servers failed")


json.dump(ask(q2), open("data/osm_streets.json", "w"), separators=(",", ":"))
d = ask(q)
els = d["elements"]
json.dump(d, open("data/osm_area.json", "w"), separators=(",", ":"))
b = sum(1 for e in els if "building" in e.get("tags", {}))
print(len(els), "elements;", b, "buildings;", len(els) - b, "POIs/other")
