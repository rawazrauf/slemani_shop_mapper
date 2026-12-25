"""Are the notes true? For each building: does it lie between the two side streets its note names (their junctions in OSM), and does OSM have
front-row buildings there that the count leaves out? Run from the tools folder: python3 checks/note_places.py"""
import json, math, sys
sys.path.insert(0, "."); import osm_notes as O, check_upload as C
from shapely.geometry import LineString, Point, Polygon
MLAT, mlon = C.MLAT, C.mlon; X = lambda la, lo: (lo * mlon, la * MLAT)
S = json.load(open("data/osm_streets.json")); S = S.get("elements", S) if isinstance(S, dict) else S
main = [e for e in S if e["id"] in (462555096, 1138708424)]; road = LineString(sorted((X(g["lat"], g["lon"]) for g in main[0]["geometry"]))); mn = {n for e in main for n in e["nodes"]}
J = {}
for e in S:
    if e["id"] in (462555096, 1138708424): continue
    for n, g in zip(e["nodes"], e["geometry"]):
        if n in mn: J.setdefault(e["tags"].get("name", "?%d" % e["id"]), []).append(road.project(Point(X(g["lat"], g["lon"]))))
at = lambda l: (J.get(l) or J.get({"Road 45": "شەقامی تەوار 45", "37": "37 Ahmad Mukhtar Jaff"}.get(l)) or [None])
D = {}; bad = 0
for side, i, n, b, P in C.draft():
    p = Polygon(P); D.setdefault((side, i), []).append((n, b, p))
rows = {}
for (side, i), L in D.items():
    g = json.load(open(("shop_mapper/" if side == "north" else "shop_mapper/south/") + "data.json"))["blocks"][i - 1]; ends = [at(g["left"]), at(g["right"])]
    for n, b, p in L:
        s = road.project(p.centroid); lo = [min(e) if side == "north" else max(e) for e in ends if e[0] is not None]
        ok = all(e[0] is None or ((min(e) < s) if (k == 0) == (side == "north") else (s < max(e))) for k, e in enumerate(ends))
        if not ok: bad += 1; print("NOT BETWEEN", side, i, n, b["n"], round(s), ends)
    order = [road.project(p.centroid) for n, b, p in L]; assert order == sorted(order, reverse=side == "south"), (side, i, order)
print("buildings outside the streets in their note:", bad)
W = O.outlines(json.load(open("data/osm_now.json"))); mine = [p for L in D.values() for n, b, p in L]; N = C.N; extra = []
for w in W.values():
    if any(k not in N for k in w["nodes"]) or len(w["nodes"]) < 4: continue
    q = Polygon(C.xy(w)); 
    if not q.is_valid or any(q.intersection(p).area > .3 * min(q.area, p.area) for p in mine): continue
    d = road.distance(q)
    if d < 22 and 0 < road.project(q.centroid) < road.length: extra.append((round(road.project(q.centroid)), round(d), w["id"], w["tags"].get("name"), round(q.area)))
print("front-row outlines in OSM that no draft covers:"); [print("  ", e) for e in sorted(extra)]
print({k: round(v[0]) for k, v in sorted(J.items(), key=lambda t: t[1][0])})
