#!/usr/bin/env python3
"""A section against OSM as it is now: what changed, buildings, shops, older points.
  cp data/around_s198.json /tmp/before.json                                     (optional, to see what changed since)
  bash fetch.sh "osm shops and streets" "west south east north" "s198"; git pull --rebase
  python3 check_section.py s198 [/tmp/before.json]
Boxes: s198 45.3939 35.5761 45.4016 35.5818, s291 45.4042 35.5788 45.4102 35.5822. Needs shapely."""
import itertools, json, math, re, sys
from shapely.geometry import LineString, Point, Polygon
ID = sys.argv[1]; SITE = f"shop_mapper/sections/{ID}"; X = json.load(open(f"data/around_{ID}.json")); t = lambda e: e.get("tags") or {}
N = {e["id"]: e for e in X if e["type"] == "node"}; W = {e["id"]: e for e in X if e["type"] == "way"}; F = json.load(open(SITE + ".geojson"))["features"]; S = json.load(open(SITE + "/shops.json"))
lon0, lat0 = F[0]["geometry"]["coordinates"][0][0]; ll = lambda a, b: ((a - lon0) * 111320 * math.cos(math.radians(lat0)), (b - lat0) * 110950); xy = lambda e: ll(e["lon"], e["lat"])
MAIN = ["shop", "amenity", "office", "tourism", "leisure", "healthcare", "craft"]; poi = lambda T: any(k in T for k in MAIN)
bl = {i: e for i, e in W.items() if "building" in t(e) and len(e["nodes"]) > 3 and all(n in N for n in e["nodes"])}; G = {i: Polygon([xy(N[n]) for n in e["nodes"]]) for i, e in bl.items()}; D = {f["properties"]["id"]: Polygon([ll(*p) for p in f["geometry"]["coordinates"][0]]) for f in F}
g = json.load(open(f"data/{ID}/road.geojson")); g = g["features"][0] if "features" in g else g; road = LineString([ll(*p[:2]) for p in g.get("geometry", g)["coordinates"]])
if len(sys.argv) > 2:
    print("== changed since the older copy"); A = {(e["type"], e["id"]): e for e in json.load(open(sys.argv[2]))}; B = {(e["type"], e["id"]): e for e in X}
    for k, e in B.items():
        o = A.get(k); u, v = t(o or {}), t(e)
        if (not o or o["version"] != e["version"]) and (u or v): print("changed" if o else "new    ", *k, e["changeset"], e["timestamp"], v.get("name", ""), {q: (u.get(q), v.get(q)) for q in {*u, *v} if u.get(q) != v.get(q) and q != "note"}, "moved" if o and k[0] == "node" and xy(o) != xy(e) else "")
    for k, e in A.items():
        if k not in B and t(e) and "source" not in t(e): print("gone   ", *k, t(e).get("name", ""))
print("== buildings"); use = {}; OUT = set((json.load(open("shop_mapper/sections/left_out.json")).get(ID) or {}).get("buildings") or [])      # what the mapper left out isn't missing (sync_left_out.py)
for f in F:
    p = f["properties"]; d = D[p["id"]]; c = max(((d.intersection(x).area / d.union(x).area, w) for w, x in G.items() if x.is_valid and x.intersects(d)), default=(0, None)); T = t(bl[c[1]]) if c[0] > .4 else {}
    if not T: print("left out" if p["id"] in OUT else "MISSING", p["id"], p.get("board", "")); continue
    use[c[1]] = p["id"]; lack = [k for k in ("building:levels", "building:colour", "mapillary", "note") if k not in T]
    if lack or c[0] < .8: print(p["id"], c[1], T.get("name", ""), f"fits {c[0]:.0%}", "without " + ", ".join(lack) if lack else "")
print(len(use), "of", len(F), "in OSM,", len(OUT - set(use.values())), "left out"); near = [w for w in G if G[w].distance(road) < 75]; print("not valid:", [w for w in near if not G[w].is_valid])
print("overlaps:", [(a, b, round(G[a].intersection(G[b]).area, 1)) for a, b in itertools.combinations(near, 2) if G[a].is_valid and G[b].is_valid and G[a].intersection(G[b]).area > .2])
for e in W.values():
    q = [xy(N[n]) for n in e["nodes"] if n in N]
    if "highway" in t(e) and len(q) > 1:
        for w in near:
            if (m := LineString(q).intersection(G[w]).length) > .5: print("street through a building:", e["id"], t(e).get("name", ""), "->", use.get(w, w), f"{m:.1f} m")
print("== shops"); norm = lambda x: re.sub(r"[^\w]+", "", (x or "").lower().replace("ي", "ی").replace("ك", "ک")); nm = lambda T: [norm(T.get(k)) for k in ("name", "name:en", "name:ckb", "name:ar") if T.get(k)]
same = lambda a, b: any(x == y or min(len(x), len(y)) > 3 and (x in y or y in x) for x in nm(a) for y in nm(b)); P = [e for e in N.values() if poi(t(e))]; seen = set()
for s in S:
    q = ll(s["lon"], s["lat"]); c = [(math.dist(xy(e), q), e["id"]) for e in P if "check_date" in t(e) and (same(t(e), s) and math.dist(xy(e), q) < 40 or t(e).get("mapillary") == s["mapillary"] and math.dist(xy(e), q) < 5)]
    if not c: print("MISSING", s["id"], s["name"] or s["tag"], "(may be up under another name: look at the checked points below)"); continue
    e = N[min(c)[1]]; seen.add(e["id"]); lack = [k for k in ("level", "mapillary", "check_date", "addr:street", "addr:city", "addr:postcode") if k not in t(e)]; out = min((g.distance(Point(xy(e))) for g in G.values()), default=99)
    if lack or out > 0: print(e["id"], t(e).get("name", ""), "without " + ", ".join(lack) if lack else "", f"{out:.1f} m outside its building" if out > 0 else "")
print(len(seen), "points for", len(S), "shops"); print("== other points within 60 m of the road (old, double or misplaced? compare with the street picture before removing)")
for e in P:
    if e["id"] not in seen and road.distance(Point(xy(e))) < 60: print(e["id"], e["user"], e["timestamp"][:10], f"{road.distance(Point(xy(e))):.0f} m", {k: v for k, v in t(e).items() if not k.startswith("addr:")})
print("== the same name twice within 150 m"); A = [(e["id"], xy(e), t(e)) for e in P] + [(w, G[w].centroid.coords[0], t(bl[w])) for w in G if poi(t(bl[w]))]
for a, b in itertools.combinations(A, 2):
    if math.dist(a[1], b[1]) < 150 and same(a[2], b[2]): print(a[0], a[2].get("name"), "|", b[0], b[2].get("name"), f"{math.dist(a[1], b[1]):.0f} m")
