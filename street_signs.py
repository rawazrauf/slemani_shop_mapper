#!/usr/bin/env python3
"""Street-name signs: Mapillary's information signs near given OSM ways, with a crop of each from its best photos, to compare with the names in OSM.
  python3 street_signs.py west south east north      -> data/street_signs.json and data/street_signs/<feature>_<n>.jpg
  python3 street_signs.py along <OSM way id> ...     -> signs/ (branch "signs"): photos every 12 m in both directions along those ways, and signs/list.json.
                                                        Photo ids alone fetch those at full size. A point "lon,lat" takes the photos within 45 m of it. For looking by eye: Mapillary misses most street-name signs.
Nothing is read automatically. Token from MLY_TOKEN."""
import base64, concurrent.futures as cf, io, json, os, sys, time, urllib.error, urllib.parse, urllib.request
import mapbox_vector_tile
from PIL import Image
T = os.environ["MLY_TOKEN"]; KEEP = 3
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
if sys.argv[1] == "along" and all(a.isdigit() and len(a) > 12 for a in sys.argv[2:]):      # photo ids: the full-size pictures
    os.makedirs("signs", exist_ok=True); L = []
    for i in sys.argv[2:]:
        r = get(i, fields="id,thumb_original_url,captured_at,geometry,computed_geometry,compass_angle,computed_compass_angle,sequence"); u = r.pop("thumb_original_url", None)
        if u: open(f"signs/{i}.jpg", "wb").write(urllib.request.urlopen(u, timeout=120).read()); L.append(r)
    json.dump(L, open("signs/list.json", "w")); print(len(L), "photos there, full size"); sys.exit()
if sys.argv[1] == "along":
    import math
    roads = {x["id"]: x["g"] for x in json.load(open("data/city_road_tags.json"))}; KX, KY = 90600, 110950; pts = []
    for a in sys.argv[2:]:
        if "," in a: pts.append((*map(float, a.split(",")), None)); continue
        g = roads[int(a)]
        for (x1, y1), (x2, y2) in zip(g, g[1:]):
            L = math.hypot((x2 - x1) * KX, (y2 - y1) * KY); h = math.degrees(math.atan2((x2 - x1) * KX, (y2 - y1) * KY)) % 360
            for q in range(max(1, round(L / 12))): t = q / max(1, round(L / 12)); pts.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1), h))
    cells = {(round(x / .001), round(y / .001)) for x, y, _ in pts for dx in (0,)}; cells = {(i + a, j + b) for i, j in cells for a in (-1, 0, 1) for b in (-1, 0, 1)}; IM = {}
    def cell(c):
        return get("images", fields="id,geometry,computed_geometry,compass_angle,computed_compass_angle,captured_at,sequence,quality_score,creator,make", bbox=",".join(f"{v:.6f}" for v in ((c[0] - .5) * .001, (c[1] - .5) * .001, (c[0] + .5) * .001, (c[1] + .5) * .001)), limit=2000).get("data", [])
    with cf.ThreadPoolExecutor(8) as ex:
        for r in ex.map(cell, sorted(cells)):
            for i in r: IM[i["id"]] = i
    ang = lambda a, b: abs((a - b + 180) % 360 - 180); P = []
    for i in IM.values():
        c = (i.get("computed_geometry") or i["geometry"])["coordinates"]; P.append((c[0], c[1], i.get("computed_compass_angle") or i.get("compass_angle") or 0, i))
    pick = {}
    for x, y, h in pts:
        near = [(math.hypot((a - x) * KX, (b - y) * KY), t, i) for a, b, t, i in P if abs(a - x) < .0006 and abs(b - y) < .0006]
        if h is None:
            seen = set()
            for d, t, i in sorted(near, key=lambda v: -(v[2].get("quality_score") or 0)):
                k = (round(t / 45) % 8, int(d // 15), "Apple" in (i.get("make") or ""))
                if d < 45 and k not in seen: seen.add(k); pick[i["id"]] = i
            continue
        for back in (0, 180):
            for apple in (True, False):
                c = [(d - 8 * (i.get("quality_score") or 0) - (i["captured_at"] / 1000 > 1767225600) * 4, i["id"], i) for d, t, i in near if d < 11 and ang(t, h + back) < 30 and ("Apple" in (i.get("make") or "")) == apple]
                if c: i = min(c)[2]; pick[i["id"]] = i
    os.makedirs("signs", exist_ok=True); print(len(IM), "photos there,", len(pick), "picked")
    def load(i):
        u = get(i, fields="thumb_2048_url").get("thumb_2048_url")
        if u: open(f"signs/{i}.jpg", "wb").write(urllib.request.urlopen(u, timeout=90).read())
    with cf.ThreadPoolExecutor(8) as ex: list(ex.map(load, pick))
    json.dump(list(pick.values()), open("signs/list.json", "w")); sys.exit()
W, S, E, N = map(float, sys.argv[1:5]); F, vals, err = {}, {}, []; n, k = 10, 6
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
