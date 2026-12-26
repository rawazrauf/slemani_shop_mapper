"""26 Dec 2026, after the south buildings went up (193815676, 193816846): two walls ended up off the photos, probably because the page let outlines be dragged in the view "As in OSM", where they look shifted on the satellite picture.
1. Block 11: the wall between the red house and the Black Ball building stands 2.1 m inside the red house in the street picture.
2. Block 2: the 8 new buildings are 1.5 m shorter at the back than the 8 that were in OSM already, so the block's back line has steps.
Writes shop_mapper/fix.json (a list: the page offers one after the other) for the buildings page."""
import json, math
from shapely.geometry import Polygon
E = json.load(open("data/osm_now.json")); N = {e["id"]: e for e in E if e["type"] == "node"}; W = {e["id"]: e for e in E if e["type"] == "way"}; MLAT, mlon = 110950, 111320 * math.cos(math.radians(35.56))
D = json.load(open("shop_mapper/south/buildings.json")); R = D["runs"]
def uv(i, r): ex, ey = r["e"]; dx, dy = (N[i]["lon"] - r["o"][1]) * mlon, (N[i]["lat"] - r["o"][0]) * MLAT; return dx * ex + dy * ey, dx * ey - dy * ex
def ll(u, v, r): ex, ey = r["e"]; return [round(r["o"][0] + (ey * u - ex * v) / MLAT, 7), round(r["o"][1] + (ex * u + ey * v) / mlon, 7)]
by = lambda s: next(w for w in W.values() if (w.get("tags") or {}).get("note", "").startswith(s))
def poly(nd, moved): return Polygon([((moved[i][1] if i in moved else N[i]["lon"]) * mlon, (moved[i][0] if i in moved else N[i]["lat"]) * MLAT) for i in nd])
def users(i): return [w["id"] for w in W.values() if i in w["nodes"]]
OUT = []
def add(id_, title, button, short, text, comment, nodes, ways, gone, touched, **more):
    v = {"way": {i: W[i]["version"] for i in touched}, "node": {i: N[i]["version"] for i in [*nodes, *gone]}}
    P = {i: poly(ways.get(i, {}).get("nd", W[i]["nodes"]), nodes) for i in touched}; assert all(p.is_valid for p in P.values())
    for i in P:
        for w in W.values():
            if "building" in (w.get("tags") or {}) and w["id"] != i and all(n in N for n in w["nodes"]) and len(w["nodes"]) > 3:
                q = P.get(w["id"]) or poly(w["nodes"], nodes); a = P[i].intersection(q).area if q.is_valid else 0; assert a < .3, (i, w["id"], a)
    for i in nodes: assert set(users(i)) <= set(touched), (i, users(i)); print(i, "moves", round(math.hypot((nodes[i][0] - N[i]["lat"]) * MLAT, (nodes[i][1] - N[i]["lon"]) * mlon), 2), "m")
    for i in gone: assert set(users(i)) <= set(ways) and not N[i].get("tags"), (i, users(i))
    print(title, "| points moved", len(nodes), "outlines", len(ways), "corners dropped", len(gone), "| areas", {W[i]["tags"]["note"][:12]: (round(poly(W[i]["nodes"], {}).area), round(P[i].area), len(ways.get(i, {}).get("nd", W[i]["nodes"])) - 1) for i in touched})
    OUT.append({"id": id_, "title": title, "button": button, "short": short, "text": text, "comment": comment, "v": v, "nodes": nodes, "ways": ways, "gone": {"way": [], "node": gone}, **more})
# 1. the wall between the red house and Black Ball
a, b = 1597653499, 1597653498; k = next(x for x in D["b"] if x["n"] == "Red house")["k"]; r = R[k]; sh = [i for i in W[a]["nodes"][:-1] if i in W[b]["nodes"]] + [i for i in W[b]["nodes"][:-1] if i not in W[a]["nodes"] and abs(uv(i, r)[0] - 1.70) < .05]
add("s11-wall", "the wall between the red house and Black Ball", "Put this wall back", "In OSM it stands 2.1 m inside the red house (south side, block 11, buildings 7 and 8).",
    "In the street picture, blue is where the red house ends and Black Ball's building starts. Green is where the wall is in OSM now. This moves it 2.1 m to the blue line. Only this wall moves.",
    "Jamal Erfan street (39), Slemani: move the wall between two buildings to where it is in the street-level photos", {i: ll(-0.37, uv(i, r)[1], r) for i in sh}, {}, [], [a, b], img="south/fix_wall.webp")
# 2. one back line for block 2
new = [w["id"] for w in W.values() if w["changeset"] == 193815676 and "between side streets 109-10 and 109-14, south" in (w.get("tags") or {}).get("note", "")]; new = [w["id"] for w in W.values() if (w.get("tags") or {}).get("note", "").find("between side streets 109-10 and 109-14, south") > 0 and w["version"] == 1]; assert len(new) == 8
k = {x["k"] for x in D["b"] if x["n"] in ("Asya", "Vet Plus", "Three-bay house")}; assert len(k) == 1; r = R[k.pop()]; block = [w["id"] for w in W.values() if "between side streets 109-10 and 109-14, south" in (w.get("tags") or {}).get("note", "")]
nodes, swap = {}, {}; allb = {i for w in block for i in W[w]["nodes"]}
for i in sorted({i for w in new for i in W[w]["nodes"]}):
    u, v = uv(i, r)
    if abs(v - 18) > .05: continue
    old = [j for j in allb if j != i and math.dist(uv(j, r), (u, 19.5)) < .1]
    if old: swap[i] = old[0]
    else: nodes[i] = ll(u, 19.5, r)
ways = {}
for w in block:
    if any(i in swap for i in W[w]["nodes"]):
        nd = [swap.get(i, i) for i in W[w]["nodes"][:-1]]; nd = [x for j, x in enumerate(nd) if x != nd[j - 1]]; assert len(nd) == len(set(nd)); ways[w] = {"nd": nd + nd[:1]}
touched = sorted({w for i in [*nodes, *swap] for w in users(i)})
add("s2-back", "the back line of south block 2", "Make the back line straight", "The 8 buildings you just added end 1.5 m before the other 8 in that block, so the line has steps.",
    "This moves the backs of the 8 new buildings 1.5 m further from the road, onto the line of the other 8. On the Mapbox roofs, that line is where the buildings end. Fronts and side walls stay where they are.",
    "Jamal Erfan street (39), Slemani: put the backs of 8 buildings on the same line as their neighbours", nodes, ways, sorted(swap), touched)
json.dump(OUT, open("shop_mapper/fix.json", "w"), separators=(",", ":"), ensure_ascii=False)
