#!/usr/bin/env python3
"""Build the Shop Mapper data from a labelled street strip: python3 build_strip.py road39_north west3d"""
import datetime as dt, importlib, json, math, os, shutil, sys
import cv2, numpy as np, pickle
from geo import xy, lonlat
from mly_inventory import load_lines
W = importlib.import_module("walk." + sys.argv[1]); NAME = sys.argv[2]
SIDE = {"title": "Road 39, north side", "dir": "", "off": 18.5, "flip": False, "batch": "batch/north.json", "walk1": "walk/walk1.json", "frames": "walk/north_2026_frames.json", **getattr(W, "SIDE", {})}
OFF = SIDE["off"]; SG = 1 if OFF > 0 else -1   # shopfront line, metres from the eastbound carriageway, north positive (from Rawaz's own points)
FL = -1 if SIDE["flip"] else 1             # the south side is seen facing south, so the street picture runs from east to west
axis = [xy(*p) for p in dict(load_lines("data/pilot_road_39.geojson"))["eastbound"]]
axis += [xy(*p) for p in SIDE.get("ext", [])]
TILE = 2000; OUTD = "shop_mapper"; SD = f"{OUTD}/{SIDE['dir']}"          # the live site's folder
m = json.load(open(f"strip/{NAME}.json")); H, TW = m["h"], m["w"]; strip = cv2.imread(f"strip/{NAME}.png")   # not there: the picture on the site stays as it is
K = float(np.median([s[0] - FL * s[1] / m["px"] for s in W.STREETS])); raw = lambda x: FL * x / m["px"] + K          # the strip is to scale: metres along the road
SX = [s[1] for s in W.STREETS]; RES = [s[0] - raw(s[1]) for s in W.STREETS]
along = lambda x: raw(x) + float(np.interp(x, SX, RES))      # pinned to the side streets
page = (lambda a: 1640 - a) if SIDE["flip"] else (lambda a: a)   # the page counts metres from left to right on the picture


def at(a, c):
    s0 = 0
    for n, ((ax, ay), (bx, by)) in enumerate(zip(axis, axis[1:])):
        L = math.hypot(bx - ax, by - ay)
        if s0 + L >= a or n == len(axis) - 2:
            t = (a - s0) / L; ux, uy = (bx - ax) / L, (by - ay) / L
            lo, la = lonlat(ax + t * (bx - ax) - uy * c, ay + t * (by - ay) + ux * c); return [round(la, 7), round(lo, 7)]
        s0 += L


def push(ll, m_in):                                        # move a point away from the road (metres), square to it
    x, y = xy(ll[1], ll[0]); d = min(((abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / math.hypot(bx - ax, by - ay) if 0 <= ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) <= (bx - ax) ** 2 + (by - ay) ** 2 else 1e9), (bx - ax, by - ay)) for (ax, ay), (bx, by) in zip(axis, axis[1:]))[1]
    L = math.hypot(*d); lo, la = lonlat(x - d[1] / L * m_in, y + d[0] / L * m_in); return [round(la, 7), round(lo, 7)]


inv = {str(f["properties"]["id"]): dict(f["properties"], c=f["geometry"]["coordinates"]) for fn in ("data/pilot_images.geojson", "data/pilot_images_iphone.geojson") for f in json.load(open(fn))["features"]}
rd_ = lambda f: json.load(open(f)) if f and os.path.exists(f) else {"shops": []}
inv.update({v["id"]: v for v in (json.load(open("data/extra_views.json")) if FL < 0 else [])})   # photos from outside the corridor inventory
batch = {s["id"]: s for s in rd_(SIDE["batch"])["shops"]}
walk = rd_(SIDE["walk1"])
w1 = {s["id"]: s for s in walk["shops"]}
new = sorted((v[1], i) for i, v in (json.load(open(SIDE["frames"])) if SIDE["frames"] else {}).items() if v[0].startswith(("Ac7", "BdZ", "SRv", "4vC")))
if strip is None:
    if not all(os.path.exists(f"{SD}strip/{t}.webp") for t in range(math.ceil(TW / TILE))): raise SystemExit(f"no strip/{NAME}.png, and pieces of the picture are missing in {SD}strip")
else: shutil.rmtree(f"{SD}strip", ignore_errors=True); os.makedirs(f"{SD}strip")
os.makedirs(f"{OUTD}/photos", exist_ok=True)


def on_axis(p):                                            # metres along the road of a lon/lat
    x, y = xy(*p); best = None; s0 = 0
    for (ax, ay), (bx, by) in zip(axis, axis[1:]):
        ex, ey = bx - ax, by - ay; L = math.hypot(ex, ey); t = max(0, min(1, ((x - ax) * ex + (y - ay) * ey) / L ** 2)); d = math.hypot(x - ax - t * ex, y - ay - t * ey)
        if best is None or d < best[0]: best = (d, s0 + t * L)
        s0 += L
    return best[1]


# drives he can step through in the photo viewer: name, sequences, and where the car stands (m) when the shop is mid-picture
DRIVES = [("1 Nov 2025", ("vUr",), 0), ("22 Jul 2026", ("SRv", "4vC"), -3), ("25 Jul 2026", ("Ac7", "BdZ", "ndP", "y0Z", "0cZ"), 2), ("14 Aug 2026", ("pBs",), -12), ("24 Aug 2026", ("GHv", "lyu", "mJL"), 12),
          ("24 Aug 2026, other way", ("uG4",), -12), ("15 Oct 2026", ("EX8", "8Au", "Vcy", "i9k", "t7S", "ohH", "aOs"), -8), ("8 Nov 2026", ("q0y",), -8)]
DRIVES = SIDE.get("drives", DRIVES)
PCS = pickle.load(open(f"strip/{NAME}.pkl", "rb")); fr26 = json.load(open(SIDE["frames"])) if SIDE["frames"] else {}; POS = {}; X0 = lambda P: P.get("x0", TW - 1 - P["U"])
for P in PCS:
    for i, n, sc in zip(P["M"].idx, P["M"].names, P["M"].sc):
        if P["sa"] - 1 <= sc <= P["sb"] + 1: q = X0(P) + P.get("dir", -1) * (sc - P["sa"]) * m["px"]; lo_, hi_ = P.get("span", (0, TW)); lo_ - 400 < q < hi_ + 400 and POS.__setitem__(n[4:-4], along(q))
want = {o["pic"] for *_, o in W.S if o.get("pic")}


def dash_of(k, x, o):                                      # the dashcam photo picked for a shop earlier
    d = (batch.get(k) or {}).get("dimg") or (batch.get(k) or {}).get("img")
    if d and inv[str(d)].get("make") == "Apple": d = None
    if k in w1: d = next((p["id"] for p in w1[k]["photos"] if p["kind"] == "Dashcam"), d)
    if new and not d and not k.startswith("K") and min(abs(r[0] - raw(x)) for r in new) < 9: d = min(new, key=lambda r: abs(r[0] - raw(x)))[1]
    return str(o.get("pic") or d or "")


PLX = "data/play_x_" + ("south" if FL < 0 else "north") + ".json"; PLX = json.load(open(PLX)) if os.path.exists(PLX) else {}; SEQX = {}      # places found by matching photos to the street picture (playback.py); better than the dashcam's GPS
for i, x in PLX.items():
    if i in inv and inv[i].get("make") != "Apple": SEQX.setdefault(inv[i]["sequence"], []).append((inv[i]["captured_at"], x))


def matched(i):                                            # metres along the road, or None
    q = sorted(SEQX.get(inv[i]["sequence"], [])); t = inv[i]["captured_at"]
    return along(np.interp(t, *zip(*q))) if len(q) > 5 and q[0][0] - 1500 <= t <= q[-1][0] + 1500 and i not in POS else None


want |= {q[2] for q in m["own"]} | {dash_of(k, x, o) for k, _, _, _, x, _, o in W.S}; drives = []; hosted = {}
for name, seqs, off in DRIVES:
    ph = os.path.exists; L = [i for i, p in inv.items() if p["sequence"][:3] in seqs and (ph(f"photos/{i}.jpg") or ph(f"{OUTD}/photos/{i}.webp")) and (p["make"] != "Apple" or i in POS or (FL < 0 and p.get("carriageway") == "eastbound"))]
    mt = {i: matched(i) for i in L}; mt = {i: a for i, a in mt.items() if a is not None}; off = 0 if len(mt) > len(L) / 2 else off
    q = sorted((mt.get(i) or POS.get(i) or (fr26[i][1] if i in fr26 else on_axis(inv[i]["c"])), i) for i in L); keep = []
    for a, i in q:
        if (name[0:5] == "1 Nov" and FL > 0) or i in want or not keep or a - keep[-1][0] >= 4.5: keep.append((a, i))
    out = []
    for a, i in keep:
        f = f"{OUTD}/photos/{i}.webp"; ap = inv[i].get("make") == "Apple"
        if not ph(f):
            im = cv2.imread(f"photos/{i}.jpg"); im = im[: int(im.shape[0] * (.76 if ap else .82))]; w2 = 1600 if ap else 1280; im = cv2.resize(im, (w2, round(im.shape[0] * w2 / im.shape[1])), interpolation=cv2.INTER_AREA); cv2.imwrite(f, im, [cv2.IMWRITE_WEBP_QUALITY, 68 if ap else 60])
            hosted[i] = im.shape[1::-1]
        else: hosted[i] = cv2.imread(f).shape[1::-1]
        out.append([i, round(page(a), 1), *hosted[i]])
    if out: drives.append({"n": name, "off": FL * off, "p": out[::FL]})
used = set(hosted) | {q[0] for f in ("data.json", "south/data.json") if f != SIDE["dir"] + "data.json" and os.path.exists(f"{OUTD}/{f}") for d in json.load(open(f"{OUTD}/{f}"))["drives"] for q in d["p"]}   # both sides share the photos folder
for f in os.listdir(f"{OUTD}/photos"):
    if f[:-5] not in used or not f.endswith(".webp"): os.remove(f"{OUTD}/photos/{f}")


def marks(x, y):                                           # where the sign is in the nearby side-facing photos (share of width and height)
    o = {}
    for P in PCS:
        s0 = P["sa"] + (x - X0(P)) * P.get("dir", -1) / m["px"]; M = P["M"]; lo_, hi_ = P.get("span", (0, TW))
        if not (P["sa"] - .5 <= s0 <= P["sb"] + .5 and lo_ - 40 <= x <= hi_ + 40): continue
        for k in np.nonzero(np.abs(M.sc - s0) < (16 if P.get("dir", -1) > 0 else 11))[0]:
            u, v, z = M.project(int(k), M.surf(np.array([s0]), np.array([m["h1"] - y / m["px"]]))); u, v = float(u[0, 0]) / M.PW, float(v[0, 0]) / (M.PH * (.76 if M.PH == 1536 else .82))
            if z[0, 0] > 0 and .02 < u < .98 and 0 < v < .99: o[M.names[k][4:-4]] = [round(u, 3), round(v, 3)]
    return o


cuts = sorted([(s[1], s[2]) for s in W.STREETS] + [(s[1], s[2]) for s in W.CUT]); shops = []
back = {}                                                  # shops above one another: each higher floor goes 1.4 m further into the building, so no two points share a spot
for k, _, _, lv, x, _, o in sorted(W.S, key=lambda q: (float(q[3] or 0), q[4])):
    if o.get("done"): continue
    r = 0
    while any(abs(x - x2) < 85 and r == r2 for x2, r2 in back.values()): r += 1
    back[k] = (x, r)
for k, name, tags, level, x, y, o in W.S:
    if k in getattr(W, "DONE", {}): o = dict(o, done=W.DONE[k])
    fr = min(m["own"], key=lambda q: max(q[0] - x, x - q[1], 0))[2]; dash = dash_of(k, x, o); cand = [dash, fr] if (o.get("new") or o.get("dash") or o.get("pic")) and dash else [fr, dash]
    shops.append({"id": k, "name": name, "tags": tags, "level": level, "x": x, "y": y, "a": round(page(along(x)), 1), "ll": at(along(x) + o.get("al", 0), o.get("of", OFF) + SG * 1.4 * back.get(k, (0, 0))[1]), "photos": [{"id": o["img"]}] if o.get("img") else [{"id": c} for c in cand if c in hosted][:1], "mk": marks(x, y),
                  "ck": o.get("ck", 0), "new": o.get("new", 0), "ku": o.get("ku", 0), "phone": o.get("ph", ""), "node": o.get("node") or o.get("done"), "done": 1 if o.get("done") else 0, "note": o.get("n", ""), **({"drop": o["dr"]} if o.get("dr") else {}), **({"two": 1} if o.get("two") else {}), **({"kn": o["kn"]} if o.get("kn") else {}), **({"kl": o["kl"]} if o.get("kl") else {}), **({"more": o["more"]} if o.get("more") else {}), **({"cd": o["cd"]} if o.get("cd") else {})})
edges = [0] + [c[0] for c in cuts] + [TW]; blocks = []
for i, (a, b) in enumerate(zip(edges, edges[1:])):
    n = [s for s in shops if a <= s["x"] < b]
    if n:                                                  # finished blocks stay, so block numbers never shift
        lab = [cuts[j][1] for j in (i - 1, i) if 0 <= j < len(cuts)]
        if a == 0 and n: a = max(0, min(s["x"] for s in n) - (700 if FL < 0 else 1400))
        blocks.append({"x0": max(0, a - 420), "x1": min(TW, b + 420), "a": a, "b": b, "left": lab[0] if i else "", "right": lab[-1] if i < len(cuts) else ""})
for t in range(math.ceil(TW / TILE) if strip is not None else 0): cv2.imwrite(f"{SD}strip/{t}.webp", strip[:, t * TILE:(t + 1) * TILE], [cv2.IMWRITE_WEBP_QUALITY, 80])
types = json.load(open("data/types.json"))
extra = [("Beauty & health", "Nail salon", B1 := {"shop": "beauty", "beauty": "nails"}), ("Beauty & health", "Nails and spa", {"shop": "beauty", "beauty": "nails;spa"}), ("Beauty & health", "Eyebrows", {"shop": "beauty", "beauty": "eyebrow"}),
         ("Beauty & health", "Vet", {"amenity": "veterinary"}), ("Clothes & accessories", "Men's clothes", {"shop": "clothes", "clothes": "men"}), ("Food & drink", "Pizza restaurant", {"amenity": "restaurant", "cuisine": "pizza"}),
         ("Food & drink", "Seafood restaurant", {"amenity": "restaurant", "cuisine": "seafood"}), ("Food & drink", "Pizza (fast food)", {"amenity": "fast_food", "cuisine": "pizza"}), ("Food & drink", "Burgers (fast food)", {"amenity": "fast_food", "cuisine": "burger"}), ("Food & drink", "Pizza and burgers (fast food)", {"amenity": "fast_food", "cuisine": "pizza;burger"}),
         ("Food & drink", "Fries (fast food)", {"amenity": "fast_food", "cuisine": "fries"}), ("Food & drink", "Crepes (fast food)", {"amenity": "fast_food", "cuisine": "crepe"}), ("Food & drink", "Vape shop", {"shop": "e-cigarette"}),
         ("Other shops", "Party supplies", {"shop": "party"}), ("Other shops", "Solar / energy", {"shop": "energy"}), ("Services & offices", "Training institute", {"amenity": "training"}), ("Services & offices", "Language school", {"amenity": "language_school"}),
         ("Services & offices", "Money exchange", {"amenity": "bureau_de_change"}), ("Services & offices", "Airline office", {"office": "airline"}), ("Services & offices", "Photographer", {"craft": "photographer"}), ("Services & offices", "Gaming lounge / arcade", {"leisure": "amusement_arcade"}), ("Services & offices", "Pool hall", {"leisure": "sports_centre", "sport": "billiards"}),
         ("Services & offices", "Advertising agency", {"office": "advertising_agency"}), ("Services & offices", "Software / IT company", {"office": "it"}), ("Services & offices", "Architect", {"office": "architect"}), ("Beauty & health", "Tattoo", {"shop": "tattoo"}), ("Services & offices", "NGO", {"office": "ngo"}), ("Services & offices", "Payment centre (bills)", {"amenity": "payment_centre"}), ("Services & offices", "Financial company office", {"office": "financial"}), ("Services & offices", "Government office", {"office": "government"}),
         ("Food & drink", "Juice bar", {"amenity": "cafe", "cuisine": "juice"}), ("Food & drink", "Chicken (fast food)", {"amenity": "fast_food", "cuisine": "chicken"}), ("Food & drink", "Döner and pizza (fast food)", {"amenity": "fast_food", "cuisine": "kebab;pizza"}),
         ("Food & drink", "Falafel and burgers (fast food)", {"amenity": "fast_food", "cuisine": "falafel;burger"}), ("Food & drink", "Italian restaurant", {"amenity": "restaurant", "cuisine": "italian"}), ("Food & drink", "Dairy", {"shop": "dairy"}),
         ("Clothes & accessories", "Women's clothes", {"shop": "clothes", "clothes": "women"}), ("Other shops", "Outdoor gear", {"shop": "outdoor"}), ("Other shops", "Antiques", {"shop": "antiques"}),
         ("Beauty & health", "Herbal medicine", {"shop": "herbalist"}), ("Beauty & health", "Nurse (injections, dressings)", {"healthcare": "nurse"}), ("Food & drink", "Falafel restaurant", {"amenity": "restaurant", "cuisine": "falafel"}), ("Food & drink", "Delicatessen (pickles, olives)", {"shop": "deli"}), ("Home & building", "Sofa workshop / upholsterer", {"craft": "upholsterer"})]
have = {json.dumps(t["t"], sort_keys=True) for t in types}; types += [{"g": g, "l": l, "t": t} for g, l, t in extra if json.dumps(t, sort_keys=True) not in have]
miss = {json.dumps(s["tags"], sort_keys=True) for s in shops if s["tags"]} - {json.dumps(t["t"], sort_keys=True) for t in types}
ways = [{"n": e["tags"].get("name:en") or e["tags"].get("name", ""), "p": [[round(g["lat"], 6), round(g["lon"], 6)] for g in e["geometry"]]} for e in json.load(open("data/osm_streets.json"))["elements"]]
_o = json.load(open("data/osm_area.json")); _o = {e["id"]: e for e in (_o.get("elements", _o) if isinstance(_o, dict) else _o)}
for s in shops:                                            # a shop that already has an OSM point keeps that point's place, unless it is clearly wrong (8 m or more)
    e = _o.get(int(s["node"])) if s["node"] and not s["done"] else None
    if e and "lat" in e and math.dist(xy(e["lon"], e["lat"]), xy(s["ll"][1], s["ll"][0])) < 8: s["ll"] = [e["lat"], e["lon"]]
fixes = []
import address39
for f in getattr(W, "FIXES", []):   # address39.fixes(side) makes the address correction for a side whose shops are in OSM already (north side: uploaded 26 Dec 2026)
    f = dict(f)
    if "near" in f: f["ll"] = push(f.pop("near"), f.pop("shift"))
    fixes.append(f)
json.dump({"key": sys.argv[1], "fixes": fixes, "in": [round(b - a, 9) for a, b in zip(at(700, OFF), push(at(700, OFF), SG))], "title": SIDE["title"], "dir": SIDE["dir"], "h": H, "w": TW, "tile": TILE, "v": SIDE.get("v", 2), "gaps": m["gaps"], "drives": drives, "k": round(1640 - K if SIDE["flip"] else K, 3), "px": m["px"], "geo": [at(along(x), OFF) for x in range(0, TW + 100, 100)], "blocks": blocks, "shops": shops, "types": types, "ways": ways, "out": W.OUT, "closed": getattr(W, "CLOSED", []), "addr": address39.ADDR if sys.argv[1].startswith("road39") else {}}, open(f"{SD}data.json", "w"), ensure_ascii=False, separators=(",", ":"))
sz = lambda d: sum(os.path.getsize(f"{d}/{f}") for f in os.listdir(d)) / 1e6
rd = [s for s in shops if not s["done"]]
print(len(rd), "shops to map;", sum(not s["ck"] for s in rd), "ready,", sum(bool(s["ck"]) for s in rd), "need a look;", len(blocks), "blocks;", len(hosted), f"photos {sz(OUTD + '/photos'):.1f} MB; strip {sz(SD + 'strip'):.1f} MB")
for b in blocks: n = [s for s in rd if b["a"] <= s["x"] < b["b"]]; print(b["left"], "-", b["right"], len(n), sum(bool(s["ck"]) for s in n))
print("types missing:", miss, "| no photo:", [s["name"] for s in rd if not s["photos"]])
