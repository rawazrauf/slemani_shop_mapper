"""Look closer at the road sections in data/probe.json ([{"n", "side", "day", "ids": [[drive id, time taken, metres along]...]}]): Mapillary's store-sign outlines in every photo,
a 1024 px copy of a photo every 30 m, and the best sign of every 14 m cut out of the full-size photo. Results in previews/ (probe.json, <n>_<side>_<day>/...). Needs MLY_TOKEN (never written out)."""
import base64, concurrent.futures as cf, io, json, math, os, time, urllib.error, urllib.parse, urllib.request
import mapbox_vector_tile as mvt
from PIL import Image
T = os.environ["MLY_TOKEN"]; P = json.load(open("data/probe.json")); os.makedirs("previews", exist_ok=True)


def raw(u, n=6):
    for k in range(n):
        try: return urllib.request.urlopen(u, timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return None
        except Exception: pass
        time.sleep(1.5 * 2 ** k)
    return None


def get(path, **q): r = raw(f"https://graph.mapillary.com/{path}?" + urllib.parse.urlencode(dict(q, access_token=T))); return json.loads(r) if r else {}


def signs(i):
    o = []
    for d in get(f"{i}/detections", fields="id,value,geometry").get("data", []):
        if d["value"] != "object--sign--store": continue
        L = next(iter(mvt.decode(base64.b64decode(d["geometry"])).values())); pts = [p for f in L["features"] for r in ([f["geometry"]["coordinates"]] if f["geometry"]["type"] != "Polygon" else f["geometry"]["coordinates"]) for p in (r if isinstance(r[0], (list, tuple)) else [r])]
        x, y = [p[0] / L["extent"] for p in pts], [1 - p[1] / L["extent"] for p in pts]; o.append([round(min(x), 4), round(min(y), 4), round(max(x), 4), round(max(y), 4)])
    return i, o


def tile(lo, la, z=14): n = 2 ** z; return int((lo + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n)
x0, y1 = tile(45.30, 35.50); x1, y0 = tile(45.52, 35.62); want = {(q, int(t)) for p in P for q, t, _ in p["ids"]}; ID = {}


def ids(a):
    r = raw(f"https://tiles.mapillary.com/maps/vtp/mly1_computed_public/2/14/{a[0]}/{a[1]}?access_token={T}"); return [((q["sequence_id"], q["captured_at"]), str(q["id"])) for q in (f["properties"] for f in ((mvt.decode(r) if r else {}).get("image") or {}).get("features", [])) if (q["sequence_id"], q["captured_at"]) in want]


for a in [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]: ID.update(ids(a))
print(len(ID), "of", len(want), "photos found")
for p in P: p["ids"] = [(ID[q, int(t)], a) for q, t, a in p["ids"] if (q, int(t)) in ID]
allid = sorted({i for p in P for i, _ in p["ids"]}); print(len(P), "drives past", len({p["n"] for p in P}), "sections,", len(allid), "photos")
with cf.ThreadPoolExecutor(14) as ex: D = dict(ex.map(signs, allid))
jobs = []
for p in P:
    f = f"previews/{p['n']}_{p['side']}_{p['day']}"; os.makedirs(f, exist_ok=True); last = -99
    for i, a in p["ids"]:
        if a - last >= 30: jobs.append(("photo", i, f"{f}/p{round(a):04d}.jpg", None)); last = a
    best = {}
    for i, a in p["ids"]:
        for b in D.get(i) or []:
            c = (b[0] + b[2]) / 2; w, h = b[2] - b[0], b[3] - b[1]
            if b[0] < .01 or b[2] > .99 or not .25 < c < .75: continue
            k = int(a // 14); s = w * h * (1 - abs(c - .5))
            if k not in best or s > best[k][0]: best[k] = (s, i, b, a)
    for k, (s, i, b, a) in sorted(best.items()): jobs.append(("crop", i, f"{f}/s{round(a):04d}_{i}.jpg", b))
size = {}


def one(j):
    kind, i, out, b = j; r = get(i, fields="width,height,make,thumb_1024_url,thumb_original_url"); size[i] = [r.get("width"), r.get("height"), r.get("make")]
    u = r.get("thumb_1024_url" if kind == "photo" else "thumb_original_url"); d = raw(u) if u else None
    if not d: return 0
    if kind == "photo": open(out, "wb").write(d); return 1
    im = Image.open(io.BytesIO(d)).convert("RGB"); W, H = im.size; mx, my = max(.12 * (b[2] - b[0]), .006), max(.25 * (b[3] - b[1]), .008)
    c = im.crop((int(max(0, b[0] - mx) * W), int(max(0, b[1] - my) * H), int(min(1, b[2] + mx) * W), int(min(1, b[3] + my) * H))); c.thumbnail((1100, 600)); c.save(out, quality=86); return 1


with cf.ThreadPoolExecutor(10) as ex: n = sum(ex.map(one, jobs))
json.dump({"signs": D, "size": size, "drives": P}, open("previews/probe.json", "w")); print(n, "of", len(jobs), "pictures;", sum(len(v or []) for v in D.values()), "store-sign outlines;", sum(not v for v in D.values()), "photos without one")
