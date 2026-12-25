"""North block 2 (25 Dec 2026): Rawaz's outlines of Peshawa and Pavillion (changeset 193770871) sit about 4 m too far east and the wall between them 6 m too far west.
New corners are read off the Mapbox roofs (sheet.html?s=1&k=0) and set back onto the ground by the number of floors. Writes shop_mapper/fix.json for the button on the buildings page."""
import json, math
import numpy as np
from shapely.geometry import Point, Polygon
E = json.load(open("data/osm_now.json")); now = {(e["type"], e["id"]): e for e in E}; D = json.load(open("shop_mapper/buildings.json")); R = D["runs"][0]; ex, ey = R["e"]; MLAT, mlon = 110950, 111320 * math.cos(math.radians(35.56))
ll = lambda u, v: [round(R["o"][0] + (ey * u + ex * v) / MLAT, 7), round(R["o"][1] + (ex * u - ey * v) / mlon, 7)]
uv = lambda la, lo: ((lo - R["o"][1]) * mlon * ex + (la - R["o"][0]) * MLAT * ey, -(lo - R["o"][1]) * mlon * ey + (la - R["o"][0]) * MLAT * ex)
# the draft's corners in the screenshot give the scale: (u, v) on the roof -> pixel
src = np.array([[-18.69 - 5.4, 11.5 + 1.5, 1], [-18.69 - 5.4, 1.5, 1], [1.09 - 5.4, 1.5, 1], [1.09 - 5.4, 13, 1], [18.69 - 5.4, 1.5, 1], [18.69 - 5.4, 13, 1]]); px = np.array([[243, 100], [136, 413], [674, 599], [780, 286], [1153, 763], [1259, 450]], float)
A = np.linalg.lstsq(px_ := np.c_[px, np.ones(6)], src[:, :2], rcond=None)[0]; print("fit error m", np.abs(px_ @ A - src[:, :2]).max().round(2))
def ground(p, n): u, v = np.array([*p, 1]) @ A; return ll(u + 1.8 * n, v - .5 * n)
PE, PA = 1597415382, 1597415383
nodes = {14520271344: ground((187, 42), 3), 14520271347: ground((95, 365), 3), 14520271345: ground((637, 112), 4), 14520271346: ground((648, 552), 4), 14520271349: ground((1222, 222), 4), 14520271348: ground((1210, 703), 4)}
P = lambda w: Polygon([(lambda q: (q[1] * mlon, q[0] * MLAT))(nodes[n]) for n in now["way", w]["nodes"][:-1]]); print({w: (P(w).is_valid, round(P(w).area)) for w in (PE, PA)}, "overlap", round(P(PE).intersection(P(PA)).area, 2))
for i, w in ((14516834182, PE), (14516390486, PE), (14516419374, PE), (14516442635, PA), (14516446081, PA)):
    e = now["node", i]; q = Point(e["lon"] * mlon, e["lat"] * MLAT); print(e["tags"].get("name:en") or e["tags"].get("name"), [round(x, 1) for x in uv(e["lat"], e["lon"])], {k: P(k).contains(q) for k in (PE, PA)}, "m from its building", round(P(w).distance(q), 1))
for e in E:
    if e["type"] == "way" and "building" in e.get("tags", {}) and e["id"] not in (PE, PA) and all(("node", n) in now for n in e["nodes"]):
        q = Polygon([(now["node", n]["lon"] * mlon, now["node", n]["lat"] * MLAT) for n in e["nodes"]]); a = max(P(PE).intersection(q).area, P(PA).intersection(q).area)
        if a > .3: print("overlaps", e["id"], round(a, 1))
    if e["type"] == "way" and "highway" in e.get("tags", {}):
        from shapely.geometry import LineString
        L = LineString([(now["node", n]["lon"] * mlon, now["node", n]["lat"] * MLAT) for n in e["nodes"] if ("node", n) in now]); m = min(L.distance(P(PE)), L.distance(P(PA)))
        if m < 4: print("road", e["id"], e["tags"].get("name"), round(m, 1))
for i in nodes: o = now["node", i]; print(i, "moves", round(math.hypot((nodes[i][0] - o["lat"]) * MLAT, (nodes[i][1] - o["lon"]) * mlon), 1), "m", [w["id"] for w in E if w["type"] == "way" and i in w["nodes"]])
print("widths", [round(math.dist(*[(nodes[n][0] * MLAT, nodes[n][1] * mlon) for n in q]), 1) for q in ((14520271347, 14520271346), (14520271346, 14520271348), (14520271344, 14520271347), (14520271349, 14520271348))])
json.dump({str(k): v for k, v in nodes.items()}, open("/tmp/fix2_nodes.json", "w"))
# the shops go with their building: each one under its own sign, at its place in the street picture (same share of the front), 2 m behind the front
S = {s["node"]: s for s in json.load(open("shop_mapper/data.json"))["shops"] if s["done"]}; c = {k: uv(*nodes[n]) for k, n in (("F", 14520271347), ("E", 14520271346), ("D", 14520271348))}
for i, (a, b, x0, x1, w) in {14516834182: ("F", "E", 18120, 19575, PE), 14516390486: ("F", "E", 18120, 19575, PE), 14516419374: ("F", "E", 18120, 19575, PE), 14516442635: ("E", "D", 19575, 20870, PA), 14516446081: ("E", "D", 19575, 20870, PA)}.items():
    f = (S[i]["x"] - x0) / (x1 - x0); u, v = [c[a][k] + (c[b][k] - c[a][k]) * f for k in (0, 1)]; o = now["node", i]; nodes[i] = ll(u, v + 2); q = Point(nodes[i][1] * mlon, nodes[i][0] * MLAT)
    print(S[i]["name"], "moves", round(math.hypot((nodes[i][0] - o["lat"]) * MLAT, (nodes[i][1] - o["lon"]) * mlon), 1), "m, inside its building:", P(w).contains(q))
json.dump({"id": "n2-1", "title": "north block 2", "button": "Correct north block 2", "short": "The outlines of Peshawa and Pavillion sit about 4 m too far east of their roofs.",
           "comment": "Jamal Erfan street (39), Slemani: move the outlines of the Peshawa and Pavillion buildings and their five shops into place",
           "text": "The two buildings get their real width and place from the Mapbox roofs: Peshawa grows about 5 m to the west, and its wall with Pavillion moves. NODO, Peshawa Ice Cream, Blnd Dental Clinic, Pavillion and Zewar move with them, so each stands behind its own sign. Only positions change, no names or other tags.",
           "v": {"way": {i: now["way", i]["version"] for i in (PE, PA)}, "node": {i: now["node", i]["version"] for i in nodes}}, "nodes": nodes, "ways": {}, "gone": {"way": [], "node": []}}, open("shop_mapper/fix.json", "w"), separators=(",", ":"), ensure_ascii=False)
