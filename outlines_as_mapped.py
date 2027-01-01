#!/usr/bin/env python3
"""Once the buildings are in OSM and reviewed: the section's file takes over the shapes OSM has, so that the pages recognise them.   python3 outlines_as_mapped.py s551 [L7=1599152151 ...]
Fetch OSM first. A building reshaped so much that check_section.py calls it MISSING needs its way number. Left-out ones keep the prepared shape."""
import contextlib, io, json, sys
ID, *X = sys.argv[1:]; sys.argv = ["x", ID]; G = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open("check_section.py").read(), G)
m = {**{i: w for w, i in G["use"].items()}, **{k: int(v) for k, v in (x.split("=") for x in X)}}
for f in (f"data/{ID}/outlines.geojson", f"shop_mapper/sections/{ID}.geojson"):
    d = json.load(open(f, encoding="utf-8")); n = 0
    for p in d["features"]:
        w = m.get(p["properties"]["id"])
        if w: q = [[[G["N"][k]["lon"], G["N"][k]["lat"]] for k in G["W"][w]["nodes"]]]; n += q != p["geometry"]["coordinates"]; p["geometry"]["coordinates"] = q
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
print(len(m), "buildings,", n, "shapes changed")
