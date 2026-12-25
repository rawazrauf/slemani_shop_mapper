#!/usr/bin/env python3
"""Street-name signs: Mapillary's information signs near given OSM ways, with a crop of each from its best photos, to compare with the names in OSM.
  python3 street_signs.py west south east north      -> data/street_signs.json and data/street_signs/<feature>_<n>.jpg
Nothing is read automatically. Token from MLY_TOKEN."""
import base64, concurrent.futures as cf, io, json, os, sys, time, urllib.error, urllib.parse, urllib.request
import mapbox_vector_tile
from PIL import Image
T = os.environ["MLY_TOKEN"]; W, S, E, N = map(float, sys.argv[1:5]); KEEP = 3
def get(path, **q):
    u = f"https://graph.mapillary.com/{path}?" + urllib.parse.urlencode(dict(q, access_token=T)); m = ""
    for k in range(5):
        try: return json.load(urllib.request.urlopen(u, timeout=60))
        except urllib.error.HTTPError as e:
            m = f"{e.code} " + e.read().decode()[:200].replace(T, "***")
            if e.code in (400, 403, 404): break
        except Exception as e: m = type(e).__name__
        time.sleep(2 ** k)
    return {"error": m}
F, vals, err = {}, {}, []; n, k = 10, 6
for i in range(n):
    for j in range(k):
        r = get("map_features", fields="id,object_value,geometry,aligned_direction,first_seen_at,last_seen_at", bbox=",".join(f"{x:.6f}" for x in (W + (E - W) * i / n, S + (N - S) * j / k, W + (E - W) * (i + 1) / n, S + (N - S) * (j + 1) / k)), limit=2000)
        if "error" in r: err.append(r["error"]); continue
        for f in r.get("data", []):
            v = f["object_value"]; vals[v] = vals.get(v, 0) + 1
            if v in ("object--sign--information", "object--sign--ambiguous", "object--sign--other") or v.startswith("information--"): F[f["id"]] = f
print(len(F), "signs;", len(err), "errors", err[:2]); print({v: c for v, c in sorted(vals.items(), key=lambda t: -t[1]) if "sign" in v or v.startswith("information")})
def box(g):
    t = mapbox_vector_tile.decode(base64.b64decode(g)); l = next(iter(t.values())); P = []
    def walk(c): P.append(c) if isinstance(c[0], (int, float)) else [walk(x) for x in c]
    [walk(f["geometry"]["coordinates"]) for f in l["features"]]; e = l["extent"]
    return [min(p[0] for p in P) / e, 1 - max(p[1] for p in P) / e, max(p[0] for p in P) / e, 1 - min(p[1] for p in P) / e]
os.makedirs("data/street_signs", exist_ok=True)
def one(f):
    r = get(f"{f['id']}/detections", fields="image,geometry"); out = []
    for d in r.get("data", []):
        try: b = box(d["geometry"]); out.append((round((b[2] - b[0]) * (b[3] - b[1]), 7), d["image"]["id"], [round(v, 4) for v in b]))
        except Exception as e: err.append(type(e).__name__)
    out.sort(reverse=True); f["seen"] = len(out); f["best"] = []
    for a, im, b in out[:KEEP]:
        i = get(im, fields="thumb_original_url,captured_at,computed_compass_angle,compass_angle,computed_geometry,geometry,sequence,creator")
        if not i.get("thumb_original_url"): continue
        try:
            p = Image.open(io.BytesIO(urllib.request.urlopen(i["thumb_original_url"], timeout=90).read())).convert("RGB"); w, h = p.size; mx, my = (b[2] - b[0]) * .5, (b[3] - b[1]) * .5
            c = p.crop((int(max(0, b[0] - mx) * w), int(max(0, b[1] - my) * h), int(min(1, b[2] + mx) * w), int(min(1, b[3] + my) * h))); c.thumbnail((700, 700)); c.save(f"data/street_signs/{f['id']}_{len(f['best'])}.jpg", quality=85)
        except Exception as e: err.append(type(e).__name__); continue
        f["best"].append({"image": im, "box": b, "px": round((b[2] - b[0]) * w), "at": i.get("captured_at"), "dir": i.get("computed_compass_angle") or i.get("compass_angle"), "ll": (i.get("computed_geometry") or i.get("geometry") or {}).get("coordinates"), "by": (i.get("creator") or {}).get("username")})
    return f
with cf.ThreadPoolExecutor(8) as ex: R = list(ex.map(one, F.values()))
json.dump(R, open("data/street_signs.json", "w"), indent=0); print(sum(len(f["best"]) for f in R), "crops;", "errors", err[:4])
