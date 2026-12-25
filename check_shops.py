"""Check uploaded shops against our list and the buildings in OSM. python3 check_shops.py <changeset> [<changeset> ...]"""
import json, math, sys
from shapely.geometry import Point, Polygon
import osm_notes as O
MLAT, mlon = 110950, 111320 * math.cos(math.radians(35.56)); CS = set(map(int, sys.argv[1:]))
E = json.load(open("data/osm_now.json")); N = {e["id"]: e for e in E if e["type"] == "node"}; xy = lambda e: (e["lon"] * mlon, e["lat"] * MLAT)
W = {e["id"]: e for e in E if e["type"] == "way" and "building" in e.get("tags", {}) and len(e["nodes"]) > 3 and all(n in N for n in e["nodes"])}
P = {i: Polygon([xy(N[n]) for n in w["nodes"]]) for i, w in W.items()}
U = [e for e in E if e.get("changeset") in CS]; S = json.load(open("shop_mapper/data.json"))["shops"]; m = lambda s: (s["ll"][1] * mlon, s["ll"][0] * MLAT)
POI = [e for e in E if e["type"] == "node" and any(k in e.get("tags", {}) for k in ("shop", "amenity", "office", "craft", "healthcare", "leisure", "tourism", "club"))]
for e in sorted(U, key=lambda e: e["lon"]):
    t = e["tags"]; p = Point(xy(e)); inn = [i for i in P if P[i].contains(p)]; b = W[inn[0]]["tags"] if inn else {}
    s = min(S, key=lambda s: math.dist(m(s), xy(e))); d = math.dist(m(s), xy(e)); lv = b.get("building:levels"); fl = t.get("level"); w = []
    if len(inn) != 1: w.append(f"in {len(inn)} buildings (nearest {min((round(q.distance(p),1), i) for i, q in P.items())})")
    if d > .5: w.append(f"moved, nearest draft {s['id']} {s['name']} {d:.1f} m")
    if lv and fl and max(map(float, fl.split(";"))) >= float(lv): w.append(f"floor {fl} but building has {lv} floors")
    if not any(k.startswith("name") for k in t): w.append("NO NAME")
    if "check_date" not in t: w.append("NO DATE")
    if not any(k in t for k in ("shop", "amenity", "office", "craft", "healthcare", "leisure", "tourism", "club")): w.append("NO TYPE")
    near = [(q["id"], q["tags"].get("name") or q["tags"].get("name:en")) for q in POI if q["id"] != e["id"] and math.dist(xy(q), xy(e)) < 25 and {str(v).lower() for k, v in q["tags"].items() if k.startswith("name")} & {str(v).lower() for k, v in t.items() if k.startswith("name")}]
    if near: w.append(f"same name nearby {near}")
    print(e["type"][0], e["id"], "v%d" % e["version"], s["id"] if d < .5 else "?", {k: v for k, v in t.items() if k != "mapillary"}, "| in", inn, lv, "|", "; ".join(w) or "ok")
