"""North block 3 after changeset 193770871: Grand Shoes was taken for a building of its own, so Noona to Barin slid 3 to 9 m east. Writes shop_mapper/fix.json, which the
buildings page offers Rawaz as one correction: walls and shops go back to where they were, his tags go with the right building. It only uploads if nothing there has changed since."""
import json, math, itertools
from shapely.geometry import Polygon, Point
now = {(e["type"], e["id"]): e for e in json.load(open("data/osm_now.json"))}; old = {(e["type"], e["id"]): e for e in json.load(open("data/v3/osm_before_193770871.json"))}; CS = 193770871
D = json.load(open("shop_mapper/buildings.json")); R = next(r for r in D["runs"] if r["id"] == "n3"); ex, ey = R["e"]; MLAT, mlon = 110950, 111320 * math.cos(math.radians(35.56))
ll = lambda u, v: [round(R["o"][0] + (ey * u + ex * v) / MLAT, 7), round(R["o"][1] + (ex * u - ey * v) / mlon, 7)]
NOONA, KAIWAN, GREY, EXTRA, BABONA = 1597409230, 1597409231, 1597409232, 1597415388, 1597415385
nodes = {}
for i in range(14520180060, 14520180074): nodes[i] = [old["node", i]["lat"], old["node", i]["lon"]]                      # the walls from Noona | Kaiwan to Barin | Leila
for i in (14516520058, 14517016827, 14517016828, 14517016829, 14517016830, 14517016831, 14517016833, 14517016835, 14517016836, 14517016837, 14517016838): nodes[i] = [old["node", i]["lat"], old["node", i]["lon"]]   # shops
nodes[14516514329] = ll(-33.5, 1.7)                                                                                         # Grand Shoes, under its sign in the white building
swap = {14520271354: 14520180062, 14520271355: 14520180063}; W = lambda i: now["way", i]
ways = {NOONA: {"nd": W(NOONA)["nodes"], "set": {"building:colour": "white", "building:levels": "3", "mapillary": "3262431247262407"}, "del": []},
        KAIWAN: {"nd": W(KAIWAN)["nodes"], "set": {"building:colour": "red;white", "building:levels": "2"}, "del": ["mapillary"]},
        GREY: {"nd": W(GREY)["nodes"], "set": {"building:colour": "grey"}, "del": []},
        BABONA: {"nd": [swap.get(n, n) for n in W(BABONA)["nodes"]], "set": {}, "del": []}}
gone = {"way": [EXTRA], "node": list(swap)}
allw = [*ways, EXTRA]; v = {"way": {i: W(i)["version"] for i in allw}, "node": {i: now["node", i]["version"] for i in [*nodes, *swap]}}
json.dump({"id": "n3-1", "title": "north block 3", "button": "Correct north block 3", "short": "The walls and shops from Noona to Barin sit 3 to 9 m too far east.", "comment": "Jamal Erfan street (39), Slemani: put the walls and shops from Noona to Barin back in place",
           "text": "Grand Shoes is part of the white Grand Beauty Palace building, not a building of its own. So the walls and shops from Noona to Barin go back 3 to 9 m west, and Grand Shoes goes under its own sign. Noona, Kaiwan and the grey building get the colours, floors and photo that belong to them. The extra narrow grey outline goes. Your other colours, names and photo links stay as they are.",
           "v": v, "nodes": nodes, "ways": ways, "gone": gone}, open("shop_mapper/fix.json", "w"), separators=(",", ":"), ensure_ascii=False)
# check the result
P = {k[1]: [e["lat"], e["lon"]] for k, e in now.items() if k[0] == "node"}; P.update(nodes); G = {}
for k, e in now.items():
    if k[0] == "way" and "building" in e["tags"] and k[1] != EXTRA:
        n = ways.get(k[1], {}).get("nd") or e["nodes"]
        if len(n) > 3 and all(i in P for i in n): G[k[1]] = Polygon([(P[i][1] * mlon, P[i][0] * MLAT) for i in n])
print("overlaps", [(a, b) for a, b in itertools.combinations(G, 2) if G[a].is_valid and G[b].is_valid and G[a].intersection(G[b]).area > .5]); print("still using a deleted corner", [k for k, e in now.items() if k[0] == "way" and k[1] not in ways and k[1] != EXTRA and set(e["nodes"]) & set(swap)])
uv = lambda p: (ex * (p[1] - R["o"][1]) * mlon + ey * (p[0] - R["o"][0]) * MLAT)
for i in [1597409229, NOONA, KAIWAN, GREY, BABONA, 1597409233, 1597409234, 1597415386, 1597409235, 1597409236]:
    n = ways.get(i, {}).get("nd") or W(i)["nodes"]; us = sorted(uv(P[q]) for q in n[:-1]); t = {**W(i)["tags"], **ways.get(i, {}).get("set", {})}; print(i, [round(x, 1) for x in (us[0], us[-1])], t.get("building:colour"), t.get("building:levels"), "|", [e["tags"].get("name:en") or e["tags"].get("name") for k, e in now.items() if k[0] == "node" and e.get("tags", {}).get("name") and G[i].contains(Point(P[k[1]][1] * mlon, P[k[1]][0] * MLAT))])
