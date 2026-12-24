#!/usr/bin/env python3
"""Mapillary's own store-sign detections (object--sign--store), as shown under "Map data > Signage - store".

  python3 mly_signs.py features     map features along Road 39 -> data/mly_store_features.json
  python3 mly_signs.py detections   outlines in every photo of data/pilot_images_iphone.geojson that faces the shops -> data/mly_store_detections.json
  python3 mly_signs.py detections south     the same for the 2026 dashcam photos of the south side -> data/mly_store_detections_south.json
Outlines only: nothing is read. Token from MLY_TOKEN."""
import base64, concurrent.futures as cf, json, os, sys, time, urllib.error, urllib.parse, urllib.request
T = os.environ["MLY_TOKEN"]; API = "https://graph.mapillary.com"
def get(path, **q):
    u = f"{API}/{path}?" + urllib.parse.urlencode(dict(q, access_token=T))
    for k in range(5):
        try: return json.load(urllib.request.urlopen(u, timeout=60))
        except urllib.error.HTTPError as e:
            m = e.read().decode()[:200].replace(T, "***")
            if e.code in (400, 403, 404): return {"error": f"{e.code} {m}"}
        except Exception as e: m = type(e).__name__
        time.sleep(2 ** k)
    return {"error": m}
road = json.load(open("data/pilot_road_39.geojson")); P = []
def pts(c): P.append(c) if isinstance(c[0], (int, float)) else [pts(x) for x in c]
[pts(f["geometry"]["coordinates"]) for f in road["features"]]
W, S, E, N = min(p[0] for p in P) - .0006, min(p[1] for p in P) - .0006, max(p[0] for p in P) + .0006, max(p[1] for p in P) + .0006
if sys.argv[1] == "features":
    out = {}; n = 12; err = []
    for i in range(n):
        for j in range(4):
            b = [W + (E - W) * i / n, S + (N - S) * j / 4, W + (E - W) * (i + 1) / n, S + (N - S) * (j + 1) / 4]
            r = get("map_features", fields="id,object_value,object_type,geometry,aligned_direction,first_seen_at,last_seen_at,images", object_values="object--sign--store", bbox=",".join(f"{x:.7f}" for x in b), limit=2000)
            if "error" in r: err.append(str(r["error"])); continue
            for f in r.get("data", []): out[f["id"]] = f
    json.dump(list(out.values()), open("data/mly_store_features.json", "w")); print(len(out), "store-sign map features;", len(err), "errors", err[:2])
else:
    SOUTH = "south" in sys.argv[2:]; OUT = "data/mly_store_detections_south.json" if SOUTH else "data/mly_store_detections.json"
    ids = [i for i, v in json.load(open("walk/south_2026_frames.json")).items() if v[0][:3] in ("CJI", "0Bs", "toK", "GeP", "Ttz", "TuO", "y0Z", "1YO", "lJL")] if SOUTH else [f["properties"]["id"] for f in json.load(open("data/pilot_images_iphone.geojson"))["features"] if f["properties"]["sequence"].startswith("vUrRQL")]
    def one(i):
        r = get(f"{i}/detections", fields="id,value,geometry"); return i, r
    out, vals, bad = {}, {}, []
    with cf.ThreadPoolExecutor(8) as ex:
        for i, r in ex.map(one, ids):
            if "error" in r: bad.append((i, r["error"])); continue
            for d in r.get("data", []): vals[d["value"]] = vals.get(d["value"], 0) + 1
            out[i] = [{"id": d["id"], "g": d["geometry"]} for d in r.get("data", []) if d["value"] == "object--sign--store"]
    json.dump(out, open(OUT, "w")); print(len(ids), "photos,", sum(map(len, out.values())), "store signs,", sum(not v for v in out.values()), "photos with none;", len(bad), "errors", bad[:2]); print(sorted(vals.items(), key=lambda t: -t[1])[:25])
