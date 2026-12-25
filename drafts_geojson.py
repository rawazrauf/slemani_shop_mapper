"""The building drafts as map layers for iD (gpx=... in the address), for looking only. python3 drafts_geojson.py
drafts/road39_roofs_mapbox.geojson: where each roof shows in the Mapbox picture. drafts/road39_buildings.geojson: the ground outlines, as the page uploads them."""
import json, math, os, importlib
B = importlib.import_module("walk.road39_buildings"); MLAT, mlon = 110950, 111320 * math.cos(math.radians(35.56)); os.makedirs("shop_mapper/drafts", exist_ok=True)
for out, lean in (("road39_buildings", (0, 0)), ("road39_roofs_mapbox", B.MAPBOX)):
    F = []
    for side, f in (("north", "shop_mapper/buildings.json"), ("south", "shop_mapper/south/buildings.json")):
        D = json.load(open(f)); s = 1 if side == "north" else -1; no = {}
        G = json.load(open(f.replace("buildings.json", "data.json")))["blocks"]
        for i, g in enumerate(G):                          # the page's numbers: buildings of a block in the order of the street picture
            m = lambda b: (D["runs"][b["k"]]["x"][b["w"][0]] + D["runs"][b["k"]]["x"][b["w"][1]]) / 2
            for n, b in enumerate(sorted((b for b in D["b"] if g["a"] <= m(b) < g["b"]), key=m), 1): no[b["id"]] = (i + 1, n)
        for b in D["b"]:
            R = D["runs"][b["k"]]; ex, ey = R["e"]; n = b["lv"] or 2; du, dv = lean[0] * n, lean[1] * n * s; v0, v1 = b["v"], b["v"] + b["d"]; k, j = no[b["id"]]
            P = [(R["w"][b["w"][i]] + du, v + dv) for i, v in ((0, v0), (1, v0), (1, v1), (0, v1))]; ll = [[round(R["o"][1] + (ex * u - ey * v * s) / mlon, 7), round(R["o"][0] + (ey * u + ex * v * s) / MLAT, 7)] for u, v in P]
            F.append({"type": "Feature", "properties": {"name": f"{side[0].upper()}{k}-{j}"}, "geometry": {"type": "LineString", "coordinates": ll + ll[:1]}})
    json.dump({"type": "FeatureCollection", "features": F}, open(f"shop_mapper/drafts/{out}.geojson", "w"), separators=(",", ":")); print(out, len(F), F[3]["properties"], F[-1]["properties"])
