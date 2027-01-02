#!/usr/bin/env python3
"""Begins data/<id>/outline.json (playbook/draw-buildings.md) from buildings_read.json: which buildings form a row, and in words between which side streets.
  python3 outline_start.py s205        never overwrites a file that's there. null and [] are what has to be read off the satellite picture."""
import json, math, os, sys
from section_geo import Line, lonlat, sec_id
sid = sec_id(sys.argv[1]); D = f"data/{sid}/"; G = Line(sid)
if os.path.exists(D + "outline.json"): sys.exit(D + "outline.json is there already")
L = json.load(open(D + "buildings_read.json")); F = json.load(open(D + "fronts.json")); P = json.load(open(D + "road.geojson"))["features"][0]["properties"]
C = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]; q = [G.R.interpolate(t, normalized=True) for t in (0, 1)]; b = math.degrees(math.atan2(q[1].x - q[0].x, q[1].y - q[0].y)); way = lambda d: C[round((d % 360) / 45) % 8]
blocks, between = [], []
for side in ("left", "right"):
    row = []; st = sorted((o for o in F["in_osm"] if o["what"] == "street" and o["side"] == side), key=lambda o: o["from_m"])
    def close():
        if not row: return
        ids = [x["order"] for x in row]; blocks.append(dict(side=side, buildings=ids, front=[], back=[], walls=[None] * (len(ids) + 1), note=""))
        m = (row[0]["from_m"] + row[-1]["to_m"]) / 2; name = lambda o: (f"side street {o['name']}" if o["name"].replace("-", "").isdigit() else o["name"]) if o["name"] else "an unnamed side street"
        a = [o for o in st if o["to_m"] <= m]; z = [o for o in st if o["from_m"] > m]
        between.append(dict(side=side, buildings=ids, text=f"between {name(a[-1])} and {name(z[0])}" if a and z else f"after {name(a[-1])}" if a else f"before {name(z[0])}" if z else "in this stretch"))
        row.clear()
    for x in [x for x in L if x["side"] == side]:
        if x["what"] == "gap" or x["osm_way"] is not None: close()      # a building that OSM has is not drawn again
        else: row.append(x)
    close()
reshape = {}                                               # each building that OSM has already: does its shape fit? No new outline is drawn there, so a rough one would stay (Rawaz, 2 Jan 2027)
for x in L:
    if x["what"] != "building" or x["osm_way"] is None: continue
    p = lonlat(*G.out(x["side"], (x["from_m"] + x["to_m"]) / 2, 35)); reshape.setdefault(x["osm_way"], dict(way=x["osm_way"], buildings=[], name=x["name"], fits=None, why="", look=f"https://ideditor-release.netlify.app/#background=Mapbox&map=19.5/{p[1]:.5f}/{p[0]:.5f}&disable_features=points,traffic_roads,service_roads,paths,indoor,landuse,boundaries,water,rail,pistes,aerialways,power,past_future,others"))["buildings"].append(f"{x['side'][0].upper()}{x['order']}")
json.dump(dict(read_by="", lean=None, lean_note="Metres east and north, per floor, from a roof down to its walls. Measure it: draw-buildings.md, last section", blocks=blocks, own=[], reshape=list(reshape.values()), later=[], guess={"left": [], "right": []}, street=P.get("name:en") or P.get("name") or "", between=between, words={"left": way(b - 90) + " side", "right": way(b + 90) + " side", "from": way(b + 180)}, remarks={}, open=[]), open(D + "outline.json", "w"), ensure_ascii=False, indent=1)
print(f"{D}outline.json: {len(blocks)} rows, {sum(len(x['buildings']) for x in blocks)} buildings to read, {len(reshape)} shapes of OSM to judge (reshape). A building that stands alone at an angle: move its number from blocks to own.")
