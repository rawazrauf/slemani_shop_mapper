#!/usr/bin/env python3
"""Draws the building outlines of a section from numbers read off the satellite picture (playbook/draw-buildings.md). Nobody places a corner by hand.
  python3 draw_outlines.py s198
Reads data/s198/outline.json (the readings) and buildings_read.json (floors, colours). Writes outlines.geojson (on the ground, for OSM) and outlines_roofs.geojson (on the roofs, to lay over the satellite picture)."""
import json, math, statistics, sys
from shapely.geometry import LineString, Point, Polygon
from section_geo import Line, lonlat, sec_id, xy
sid = sec_id(sys.argv[1]); D = f"data/{sid}/"; G = Line(sid); O = json.load(open(D + "outline.json")); L = {(b["side"], b["order"]): b for b in json.load(open(D + "buildings_read.json"))}
A = json.load(open(f"data/around_{sid}.json")); N = {n["id"]: xy(n["lon"], n["lat"]) for n in A if n["type"] == "node"}; W = [w for w in A if w["type"] == "way" and w.get("tags") and all(i in N for i in w["nodes"])]
lean_map = O["lean"] if isinstance(O["lean"], dict) else {"Mapbox": O["lean"]}; E, NO = lean_map["Mapbox"] or (0, 0); bad, look, todo, out = [], [], [], []
if lean_map["Mapbox"] is None: todo.append("lean: not measured yet")


def at(line, s):                                           # c of a front or back line at s
    line = sorted(line); a, b = line[0], line[-1]
    for p, q in zip(line, line[1:]):
        if p[0] <= s <= q[0]: a, b = p, q; break
    return a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0])


def lean(side, s, floors):                                 # what to add to a roof reading to come down to the ground, along and away from the road
    _, _, u = G._at(s); k = 1 if side == "left" else -1; return (E * u[0] + NO * u[1]) * floors, k * (-E * u[1] + NO * u[0]) * floors


def put(side, o, roof, ground, note):
    b = L[side, o]; p = Polygon(ground); r = Polygon(roof)
    if not p.is_valid or p.area < 15: bad.append(f"{side} {o}: the outline crosses itself or is tiny; check the readings"); return
    out.append({"side": side, "order": o, "p": p, "r": r, "b": b, "note": note, "w": LineString(ground[:2]).length})


for B in O["blocks"]:
    side, ids, walls = B["side"], B["buildings"], B["walls"]; name = f"{side} {ids[0]} to {ids[-1]}"
    if any((side, i) not in L or L[side, i]["what"] == "gap" for i in ids): bad.append(f"{name}: a number that isn't a building in buildings_read.json"); continue
    if len(walls) != len(ids) + 1: bad.append(f"{name}: {len(ids)} buildings need {len(ids) + 1} walls, there are {len(walls)}"); continue
    if not B["front"] or not B["back"]: todo.append(f"{name}: front and back line not read yet"); continue
    if any(w is None for w in walls): todo.append(f"{name}: {sum(w is None for w in walls)} walls not read yet"); continue
    walls = [w if isinstance(w, list) else [w, w] for w in walls]
    inner = [abs(w[0] - L[side, i]["from_m"]) for w, i in zip(walls[1:-1], ids[1:])]
    if len(inner) > 2 and max(inner) <= 1: look.append(f"{name}: every wall is where the list has it, within 1 m. Read off the roofs, or taken from the list?")
    if any(b[0] - a[0] < 2 or b[1] - a[1] < 1 for a, b in zip(walls, walls[1:])): bad.append(f"{name}: walls have to go up, from low metres to high"); continue
    fl = [L[side, i]["floors"] for i in ids]; mid = statistics.median(fl); cut = {}
    for k, w in enumerate(walls):                          # a shared wall is read on the roof of the taller neighbour, so it leans with that one
        f = max(fl[max(0, k - 1):k + 1]); cut[k] = (w, lean(side, w[0], f)[0], lean(side, w[0], mid)[1])
    for k, i in enumerate(ids):
        own_c = {"front": B.get("fronts", {}).get(str(i)), "back": B.get("backs", {}).get(str(i))}      # one number, or two: at its first wall and at its second
        def corner(j, end, moved):
            w, ds, dc = cut[j]; cf, cb = at(B["front"], w[0]), at(B["back"], w[1]); c = own_c[end]; c = (cf if end == "front" else cb) if c is None else c[j - k] if isinstance(c, list) else c
            a, b = (G.out(side, s + ds * moved, q + dc * moved) for s, q in ((w[0], cf), (w[1], cb))); f = (c - cf) / (cb - cf); return a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])   # on one straight wall, however deep each neighbour is
        q = [(k, "front"), (k + 1, "front"), (k + 1, "back"), (k, "back")]; put(side, i, [corner(*c, False) for c in q], [corner(*c, True) for c in q], B.get("note", ""))
for B in O["own"]:
    side, i, pts = B["side"], B["building"], B["points"]
    if not pts: todo.append(f"{side} {i}: corners not read yet"); continue
    d = lean(side, pts[0][0], L[side, i]["floors"]); put(side, i, [G.out(side, *q) for q in pts], [G.out(side, s + d[0], c + d[1]) for s, c in pts], B.get("note", ""))

out.sort(key=lambda q: (q["side"], q["order"]))           # rows and single buildings in the order in which they stand
for q in out:                                              # where a neighbour's corner sits on this wall, the wall gets a point there, so that both share it in OSM
    c = list(q["p"].exterior.coords)[:-1]
    for r in out:
        for v in list(r["p"].exterior.coords)[:-1]:
            if r is q or any(math.dist(v, w) < .15 for w in c): continue
            n = min(range(len(c)), key=lambda n: LineString([c[n], c[(n + 1) % len(c)]]).distance(Point(v)))
            if LineString([c[n], c[(n + 1) % len(c)]]).distance(Point(v)) < .1: c.insert(n + 1, v)
    q["p"] = Polygon(c)

have = {(q["side"], q["order"]) for q in out}; later = {(q["side"], q["building"]): q["why"] for q in O["later"]}; notes = [k for k in ({(q["side"], q["order"]) for q in out}) if not any(g["side"] == k[0] and k[1] in g["buildings"] for g in O.get("between", []))]
if notes: todo.append(f"between: no place in words yet for {', '.join(f'{a} {b}' for a, b in sorted(notes))}")
if "reshape" in O:                                         # buildings that OSM has: somebody has to say whether the shape there is good enough. Files from before 2 Jan 2027 don't have the list
    judged = {r.get("way"): r for r in O["reshape"]}
    for k, b in L.items():
        if b["what"] != "building" or b["osm_way"] is None: continue
        r = judged.get(b["osm_way"]); t = f"{k[0]} {k[1]} {b['name']}".strip()
        if not r or r.get("fits") not in (True, False): todo.append(f"reshape: {t}: does the shape of OSM way {b['osm_way']} fit the building? fits is true or false")
        elif r["fits"] is False and not str(r.get("why") or "").strip(): todo.append(f"reshape: {t}: say in why what is wrong with way {b['osm_way']}")
named = {(b["side"], i) for b in O["blocks"] for i in b["buildings"]} | {(b["side"], b["building"]) for b in O["own"]}
for k, b in L.items():
    if b["what"] == "building" and b["osm_way"] is None and k not in named and k not in later: bad.append(f"{k[0]} {k[1]} {b['name']}: in none of the lists")
WD = lambda t: float(t["width"]) if t.get("width", "").replace(".", "").isdigit() else 3.5 * int(t["lanes"]) + 1 if t.get("lanes", "").isdigit() else {"trunk": 11, "primary": 9, "secondary": 8, "tertiary": 7, "service": 4}.get(t["highway"].removesuffix("_link"), 6)
road = [(LineString([N[i] for i in w["nodes"]]), WD(w["tags"]) / 2, w) for w in W if "highway" in w["tags"] and w["tags"]["highway"] not in ("footway", "path", "steps", "cycleway", "pedestrian") and len(w["nodes"]) > 1]
osm = [(Polygon([N[i] for i in w["nodes"]]).buffer(0), w["id"]) for w in W if "building" in w["tags"] and len(w["nodes"]) > 3]
for n, q in enumerate(out):
    t = f"{q['side']} {q['order']} {q['b']['name']}".strip(); b = q["b"]; s = [G.sc(p)[1] for p in q["p"].exterior.coords]; m = (min(s) + max(s)) / 2
    for r in out[n + 1:]:
        if q["p"].intersection(r["p"]).area > .5: bad.append(f"{t}: overlaps {r['side']} {r['order']} by {q['p'].intersection(r['p']).area:.0f} m2")
    for p, w in osm:
        if w != b["osm_way"] and q["p"].intersection(p).area > .7 * q["p"].union(p).area: continue      # this outline itself, already uploaded
        if w != b["osm_way"] and q["p"].intersection(p).area > .5: (look if w in O.get("wrong_osm", []) else bad).append(f"{t}: overlaps OSM building {w} by {q['p'].intersection(p).area:.0f} m2")
    for l, h, w in road:
        d = l.distance(q["p"]) - h
        if d < 0: (look if w["tags"]["highway"] == "service" or d > -1 or w["id"] in O.get("wrong_osm", []) else bad).append(f"{t}: {-d:.1f} m inside the street {w['tags'].get('name:en') or w['tags'].get('name') or w['id']}")
    if abs(q["w"] - (b["to_m"] - b["from_m"])) > 6: look.append(f"{t}: {q['w']:.0f} m wide, the list says {b['to_m'] - b['from_m']} m")
    if abs(m - (b["to_m"] + b["from_m"]) / 2) > 12: look.append(f"{t}: at {m:.0f} m, the list says {(b['to_m'] + b['from_m']) / 2:.0f} m. Right building?")
rows = json.load(open(D + "fronts.json"))["rows"]
def photo(q):                                              # the wide and the nearer photo taken closest to the middle of the front
    s = [G.sc(v)[1] for v in list(q["r"].exterior.coords)[:2]]; m = sum(s) / 2; r = min((r for r in rows if r["side"] == q["side"]), key=lambda r: abs(r["at"] - m)); return O.get("photos", {}).get(f"{q['side'][0].upper()}{q['order']}") or [f["id"] for f in r["photos"][:2] if f]      # "photos" in outline.json: better ones, chosen by hand; the first goes into OSM
def where(q):                                              # note=: where it is, for any mapper. Our own labels (L4, section 198) mean nothing in OSM
    g = next((g for g in O.get("between", []) if g["side"] == q["side"] and q["order"] in g["buildings"]), None); w = O.get("words")
    return f"Building {g['buildings'].index(q['order']) + 1} {g['text']}, {w[q['side']]} of {O['street']}, counted from the {w['from']}" if g and w else ""
def save(name, key):
    F = [{"type": "Feature", "properties": {"id": f"{q['side'][0].upper()}{q['order']}", "side": q["side"], "order": q["order"], "guess": q["order"] in O.get("guess", {}).get(q["side"], []), "photos": photo(q), **({"picked": True} if f"{q['side'][0].upper()}{q['order']}" in O.get("picked", []) else {}), "note": where(q), "board": q["b"]["name"], "building": q["b"]["kind"], "building:levels": q["b"]["floors"], "levels_sure": q["b"]["floors_sure"], "building:colour": q["b"]["colour"], "remark": O.get("remarks", {}).get(f"{q['side'][0].upper()}{q['order']}", "")}, "geometry": {"type": "Polygon", "coordinates": [[lonlat(*p) for p in q[key].exterior.coords]]}} for q in out]
    json.dump({"type": "FeatureCollection", "street": O.get("street", ""), "lean": lean_map, "open": O.get("open", []), "sides": {k: v[0].upper() + v[1:] for k, v in O.get("words", {}).items() if k != "from"}, "features": F}, open(D + name, "w"), ensure_ascii=False)
save("outlines.geojson", "p")
R = [{"type": "Feature", "properties": {}, "geometry": {"type": "LineString", "coordinates": [lonlat(*p) for p in q["r"].exterior.coords]}} for q in out]      # lines, not areas: iD would shade areas and hide the roof edges
R += [{"type": "Feature", "properties": {"name": f"{q['side'][0].upper()}{q['order']}"}, "geometry": {"type": "Point", "coordinates": lonlat(q["r"].centroid.x, q["r"].centroid.y)}} for q in out]
json.dump({"type": "FeatureCollection", "features": R}, open(D + "outlines_roofs.geojson", "w"))
print(f"{len(out)} outlines drawn, {len(later)} left for the mapper, {sum(r.get('fits') is False for r in O.get('reshape', []))} shapes of OSM for the mapper to correct")
for h, l in (("TO DO", todo), ("LOOK ", look), ("WRONG", bad)):
    for t in l: print(h, t)
print("RESULT:", "not finished" if bad or todo else "the outlines are complete. Now a person compares them with the satellite picture.")
