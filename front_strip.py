#!/usr/bin/env python3
"""One picture of all building fronts along one side of a section, to scale, on the fronts we know from the map.
  python3 front_strip.py s198 left /tmp/photos      photos/ from the branch "photos"; where each photo was taken comes from data/<section>/cameras.json (front_picture.py)
Writes the check picture data/<section>/front_<side>_check.jpg with the walls of outlines.geojson, the same in 80 m parts to look at (/tmp/f_<section>/look/), and for the page data/<section>/front/ (tiles, and <side>.json: metres <-> pixels, which photo is where).
data/<section>/pins.json lines the picture up with the map; read it off the check picture, where every front should fill its yellow box:
  "move": {"r3/2": 6.5}      metres to move one solved piece along the road (the names are printed), where something shows twice or is missing
  "depth": {"r2/0": -8}      how far the fronts are from where the map has them, for one piece, where the script's own guess (printed as "fronts at") jumps about and signs show twice; try a few and take the one with clean joins
  "lane": {"r2/0": -3}       where the car really drove, metres from the section's line towards this side (minus: beyond the line). For pieces whose photos Mapillary puts beside the road: buildings then come out too wide, too narrow or twice. Read it off the satellite picture (which carriageway?)
  "skip": ["l1/1"]           pieces, or numbers of single photos, that spoil the picture: windscreen, sky, a lorry
  "place": {"1888521292528910": [23.5, -1.3, 12]}      a single photo put where it was taken: metres along, metres from the line towards this side, and how far it is turned from straight across (degrees, anticlockwise). Found by fitting four or more walls that show in it and on the satellite picture. Works for photos of a skipped piece too
  "front_at": {"left": [[318, 53], [346, 51]]}      metres along, metres from the line: where a front stands that has no outline, such as a gate
  "left": [[61.5, 62], [140, 142.5]]      metres in the picture, metres on the map, for walls that are certain on the satellite picture. In between it is stretched evenly.
Use few pins, 30 m or more apart: a wall you didn't pin that still fits is a real confirmation."""
import glob, json, math, os, sys
import cv2, numpy as np
from scipy.ndimage import gaussian_filter1d
from section_geo import Line, lonlat, sec_id, xy
sid, side, PH = sec_id(sys.argv[1]), sys.argv[2], sys.argv[3]; WD = f"/tmp/f_{sid}/"; os.makedirs(WD + "look", exist_ok=True); CAMS = json.load(open(f"data/{sid}/cameras.json")); D = f"data/{sid}/"; G = Line(sid); PX, TOP, LOW = 30, 27., -2.6                 # pixels per metre; metres above and below the camera
UPC = np.array([.002, -.998, .062]); VIEW = {v["id"]: v for v in json.load(open(PH + "/views.json"))["photos"]}; PIN = json.load(open(D + "pins.json")) if os.path.exists(D + "pins.json") else {}
S = np.arange(0, G.L, 1 / PX); H = np.arange(TOP, LOW, -1 / PX)
F = [f for f in json.load(open(D + "outlines.geojson"))["features"] if f["properties"]["side"] == side]
if not F:                                                 # no new building on this side: the ones OpenStreetMap has, or a plain line; pins.json may say how far away it is: "front": {"left": 45}
    N_ = {e["id"]: e for e in json.load(open(D + "osm_now.json")) if e["type"] == "node"}; OW = {w["id"]: w for w in json.load(open(D + "osm_now.json")) if w["type"] == "way"}
    for b in json.load(open(D + "buildings_read.json")):
        if b["side"] == side and b["osm_way"] in OW: F.append({"properties": {"id": "in OSM", "building:levels": b["floors"] or "", "levels_sure": True}, "geometry": {"coordinates": [[[N_[i]["lon"], N_[i]["lat"]] for i in OW[b["osm_way"]]["nodes"]]]}})
def fronts():                                              # c of the building fronts at every metre: each outline's edge nearest the road, straight on across gaps
    pts = []
    for f in F:
        q = [G.sc(xy(*p))[1:] for p in f["geometry"]["coordinates"][0][:-1]]; e = min(((a, b) for a, b in zip(q, q[1:] + q[:1]) if abs(a[0] - b[0]) > 4), key=lambda e: e[0][1] + e[1][1]); a, b = sorted(e); pts += [(a[0] + .05, a[1]), (b[0] - .05, b[1])]; f["w"] = (a[0], b[0])
    pts += [tuple(p) for p in PIN.get("front_at", {}).get(side, [])]
    if side in PIN.get("front", {}) or not pts: return np.full(len(S), float(PIN.get("front", {}).get(side, 35)))
    pts.sort(); return np.interp(S, [p[0] for p in pts], [p[1] for p in pts])
CF = fronts(); FR = np.array([G.out(side, s, c) for s, c in zip(S, CF)])                                                  # the picture surface on the map, metres
def project(c, s, h):                                      # picture surface at columns s, heights h -> photo pixels
    W = np.zeros((len(h), len(s), 3), "f4"); W[..., 0] = np.interp(s, S, FR[:, 0]); W[..., 1] = np.interp(s, S, FR[:, 1]); W[..., 2] = c["C"][2] + h[:, None]; q = (W - c["C"]) @ c["R"].T; z = q[..., 2]; x, y = q[..., 0] / z, q[..., 1] / z
    f, cx, cy, k1, k2 = c["f"]; e = np.minimum(x * x + y * y, 2.2); r = 1 + k1 * e + k2 * e * e; return (f * x * r + cx).astype("f4"), (f * y * r + cy).astype("f4"), z
def depth(V, n):                                           # how far the fronts really are: at the right distance neighbouring photos show the same thing at the same place
    A = [(V[i], V[j]) for i in range(0, len(V) - 2, 2) for j in (i + 2, i + 4) if j < len(V) and 2 < np.linalg.norm(V[i]["C"] - V[j]["C"]) < 14]; A = A[:: max(1, len(A) // 26)]; h = np.arange(17, 3, -.1); E = np.arange(-18, 14.1, .5); g = {}; tot = np.zeros(len(E)); cnt = 0
    for a, b in A:
        for c in (a, b):
            if c["file"] not in g: q = cv2.imread(c["file"], 0).astype("f4"); g[c["file"]] = cv2.GaussianBlur(q, (0, 0), 1.5) - cv2.GaussianBlur(q, (0, 0), 12)
        s0 = G.sc((a["C"][:2] + b["C"][:2]) / 2)[1]; s = np.arange(max(0, s0 - 12), min(G.L, s0 + 12), .1)
        if len(s) < 60: continue
        sc_ = []
        for e in E:                                        # moving the camera towards the fronts is the same as moving the fronts away
            P = []
            for c in (a, b): d = dict(c, C=c["C"] - np.array([*n, 0]) * e); u, v, z = project(d, s, h); P.append((cv2.remap(g[c["file"]], u, v, cv2.INTER_LINEAR), (z > 5) & (u > 8) & (u < 2040) & (v > 4) & (v < 620)))
            m = P[0][1] & P[1][1]; x, y = P[0][0][m], P[1][0][m]; sc_.append((x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum() + 1) if m.sum() > 3000 else 0)
        tot += np.array(sc_); cnt += 1
    tot = gaussian_filter1d(tot / max(cnt, 1), .8); return float(E[tot.argmax()]), float(tot.max() - np.median(tot))
RAW, KEY = WD + f"raw_{side}.npz", json.dumps([PIN.get("move", {}), PIN.get("depth", {}), PIN.get("front", {}), PIN.get("lane", {}), PIN.get("skip", []), PIN.get("place", {}), PIN.get("front_at", {}), CF.round(2).tolist()[::300], CAMS]); old = np.load(RAW) if os.path.exists(RAW) else None; again = old is not None and str(old["key"]) == KEY      # only pins of walls changed: the picture itself is kept
CAM = []
for w in [] if again else sorted(k for k in CAMS if k[0] == side[0]):
    for m in sorted(CAMS[w]):
        PLACE = PIN.get("place", {}); out_ = os.path.basename(w) + "/" + os.path.basename(m) in PIN.get("skip", [])
        if out_ and not any(i[0] in PLACE for i in CAMS[w][m]["photos"]): continue
        I = CAMS[w][m]["photos"]; ids = [i[0] for i in I]; R = np.array([i[1] for i in I]).reshape(-1, 3, 3); T = np.array([i[2] for i in I]); C = -np.einsum("nji,nj->ni", R, T)
        up = np.einsum("nji,j->ni", R, UPC).mean(0); up /= np.linalg.norm(up); e1 = C[-1] - C[0]; e1 -= up * (e1 @ up); e1 /= np.linalg.norm(e1); B = np.stack([e1, np.cross(up, e1), up])
        P = (C @ B.T)[:, :2]; Q = np.array([xy(*VIEW[i]["computed_geometry"]["coordinates"]) for i in ids]); lane = PIN.get("lane", {}).get(os.path.basename(w) + "/" + os.path.basename(m))
        if lane is not None: Q = np.array([G.out(side, G.sc(q)[1], float(lane)) for q in Q])      # Mapillary's positions can lie 30 m beside the road; the car was in its lane
        keep = np.ones(len(P), bool)
        sg = np.array([G.sc(q)[1] for q in Q]); med = np.array([np.median(sg[max(0, i - 4):i + 5]) for i in range(len(sg))]); keep = np.abs(sg - med) < 12; pc, qc = P @ [1, 1j], Q @ [1, 1j]; km = np.abs(np.r_[0, np.cumsum(np.abs(np.diff(pc)))])
        run = np.abs(np.r_[0, np.cumsum(np.abs(np.diff(np.array([np.median(qc[max(0, i - 2):i + 3].real) + 1j * np.median(qc[max(0, i - 2):i + 3].imag) for i in range(len(qc))]))))]); km = km * (run[-1] / max(km[-1], 1e-9)); pin = PIN.get("move", {}).get(os.path.basename(w) + "/" + os.path.basename(m), 0); fit = []
        if km[-1] < 12: print(os.path.basename(w), os.path.basename(m), len(I), "photos: the car hardly moved, left out"); continue
        for i in range(len(P)):                            # turn, scale and move the solved drive onto the map (complex numbers). Long drives bend a little, so every camera is fitted with the ones within some 50 m
            g = np.exp(-((km - km[i]) / 50) ** 2 / 2) * keep
            for _ in range(5): g_ = g / g.sum(); pm, qm = g_ @ pc, g_ @ qc; a = (g_ * np.conj(pc - pm)) @ (qc - qm) / (g_ @ np.abs(pc - pm) ** 2); err = np.abs(a * (pc - pm) + qm - qc); e0 = np.median(err[g > .1]) + .3; g = np.exp(-((km - km[i]) / 50) ** 2 / 2) * keep / (1 + (err / (2 * e0)) ** 2) ** 2
            fit.append((a, qm - a * pm, err[i]))
        n_err = np.median([f[2] for f in fit]); zc = np.median([abs(f[0]) for f in fit]) * np.array([(B @ c)[2] for c in C]); V = []; cam = np.array(CAMS[w][m]["lens"])
        if not n_err <= 6: print(os.path.basename(w), os.path.basename(m), len(I), "photos: doesn't fit the map, left out"); continue
        for i, id_ in enumerate(ids):
            a, b, _ = fit[i]; rot = a / abs(a); A = np.array([[rot.real, -rot.imag, 0], [rot.imag, rot.real, 0], [0, 0, 1]]) @ B; q = a * pc[i] + b; s0 = G.sc((q.real, q.imag))[1]; _, _, u = G._at(s0); V.append(dict(id=id_, R=R[i] @ A.T, C=np.array([q.real + u[0] * pin, q.imag + u[1] * pin, zc[i]]), f=cam, s=s0 + pin, drive=os.path.basename(w), file=f"{PH}/{id_}.jpg"))
        V = [v for v in V if v["id"] in PLACE or not (out_ or v["id"] in PIN.get("skip", []))]
        if not V: continue
        for v in V:                                        # single photos put where they were taken
            if v["id"] in PLACE:
                s0, c0, h0 = PLACE[v["id"]]; u = np.array(G.out(side, s0, 1)) - np.array(G.out(side, s0, 0)); d = v["R"][2, :2]; t = math.atan2(u[1], u[0]) + math.radians(h0) - math.atan2(d[1], d[0]); v["R"] = v["R"] @ np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]).T; v["C"][:2] = G.out(side, s0, c0); v["s"] = s0
        lo, hi = min(v["s"] for v in V), max(v["s"] for v in V); mids = np.linspace(lo, hi, max(1, round((hi - lo) / 30)) + 1)[:-1] + (hi - lo) / max(1, round((hi - lo) / 30)) / 2; got = []
        for x in mids:
            L_ = [v for v in V if abs(v["s"] - x) < 24]; n_ = np.array(G.out(side, x, 1)) - np.array(G.out(side, x, 0)); got.append((x, *depth(L_, n_)))
        w_ = np.array([max(1e-3, g[2] - .015) for g in got]); D_ = np.array([g[1] for g in got])
        far = PIN.get("depth", {}).get(os.path.basename(w) + "/" + os.path.basename(m))
        if far is None and lane is not None: far = 0      # with the car in its lane the fronts are where the outlines have them
        if far is not None: D_ = np.full(len(got), float(far)); w_ = np.ones(len(got))
        for v in [v for v in V if v["id"] not in PLACE]: q = w_ * np.exp(-((mids - v["s"]) / 18) ** 2 / 2); dc = float(q @ D_ / q.sum()); n_ = np.array(G.out(side, v["s"], 1)) - np.array(G.out(side, v["s"], 0)); v["C"][:2] -= n_ * dc
        print(os.path.basename(w), os.path.basename(m), len(I), "photos,", round(lo), "to", round(hi), "m, off the map by", round(float(n_err), 1), "m, pin", pin, "| fronts at:", " ".join(f"{x:.0f}:{d:+.1f}({c:.2f})" for x, d, c in got)); CAM += V
CAM.sort(key=lambda c: c["s"]); print(*([len(CAM), "photos on the map,", side] if not again else ["only the pins of walls changed", side])); n = len(S)
def make():
    REACH = 24; step = PX // 2; col = np.arange(0, n, step); COST = np.full((len(CAM), len(col)), 9., "f4"); hh = np.arange(20, .5, -.25)
    for i, c in enumerate(CAM):                                # how good each photo is for each half metre: little greenery and sky in front, little slant, inside the photo
        g = cv2.imread(c["file"]).astype("f4"); green = ((2 * g[..., 1] - g[..., 0] - g[..., 2]) > 18).astype("f4"); gy = g.mean(2); rough = np.sqrt(np.maximum(cv2.blur(gy * gy, (9, 9)) - cv2.blur(gy, (9, 9)) ** 2, 0)); leaf = ((rough > 22) & (g.max(2) - g.min(2) < 60) & (gy < 125) & (g[..., 1] >= g[..., 0] - 4) & (g[..., 1] >= g[..., 2] - 4)).astype("f4"); green = np.minimum(cv2.blur(np.maximum(green, .8 * leaf), (31, 31)), 1); s = S[col]; near = np.abs(s - c["s"]) < REACH
        if not near.any(): continue
        u, v, z = project(c, s[near], hh); ok = (z > 5) & (u > 8) & (u < 2040) & (v > 4) & (v < 1060); cover = cv2.remap(green, u, v, cv2.INTER_LINEAR); w = ok.mean(0)
        COST[i, near] = 2.2 * np.where(ok, cover, 0).sum(0) / np.maximum(ok.sum(0), 1) + 1.2 * (1 - w) + .9 * (np.abs(s[near] - c["s"]) / REACH) ** 2 + np.where(ok[-12:].mean(0) < .5, 3, 0)
    # what stands in the way (poles, boxes, trees, cars) is somewhere else in every photo; the front stays. So: how far is each photo from the middle value of all of them?
    q4 = np.arange(0, n, PX // 4); hl = np.arange(18, -.5, -.25); LOWR = np.full((len(CAM), len(hl), len(q4), 3), np.nan, "f2")
    for i, c in enumerate(CAM):
        near = np.abs(S[q4] - c["s"]) < REACH
        if near.any(): u, v, z = project(c, S[q4][near], hl); t = cv2.remap(cv2.blur(cv2.imread(c["file"]), (9, 9)), u, v, cv2.INTER_LINEAR).astype("f4"); t[~((z > 5) & (u > 8) & (u < 2040) & (v > 4) & (v < 1060))] = np.nan; LOWR[i][:, near] = t
    import warnings; warnings.simplefilter("ignore"); mid = np.concatenate([np.nanmedian(LOWR[:, :, k:k + 200].astype("f4"), 0) for k in range(0, len(q4), 200)], 1)
    for i in range(len(CAM)): far_ = np.nanmean(np.minimum(np.abs(LOWR[i] - mid).mean(2), 90) / 90, 0); COST[i] += 3.0 * np.interp(S[col], S[q4], np.nan_to_num(cv2.blur(np.nan_to_num(far_, nan=1.)[None], (5, 1))[0], nan=1.))
    best = COST[:, 0].copy(); back = np.zeros((len(CAM), len(col)), int)                    # few changes from one photo to the next
    for j in range(1, len(col)): k = int(best.argmin()); jump = best[k] + 1.6; stay = best <= jump; back[:, j] = np.where(stay, np.arange(len(CAM)), k); best = np.where(stay, best, jump) + COST[:, j]
    pick = [int(best.argmin())]
    for j in range(len(col) - 1, 0, -1): pick.append(int(back[pick[-1], j]))
    pick = np.array(pick[::-1]); runs = []; a = 0
    for j in range(1, len(col) + 1):
        if j == len(col) or pick[j] != pick[a]: runs.append((int(pick[a]), int(col[a]), int(col[j]) if j < len(col) else n)); a = j
    OUT = np.zeros((len(H), n, 3), "f4"); WT = np.zeros((1, n, 1), "f4"); FE = 12
    for i, a, b in runs:
        if COST[i, a // step:max(b // step, a // step + 1)].min() >= 9: continue
        lo, hi = max(0, a - FE), min(n, b + FE); u, v, z = project(CAM[i], S[lo:hi], H); t = cv2.remap(cv2.imread(CAM[i]["file"]), u, v, cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderValue=(28, 24, 22)).astype("f4"); t[z < 3] = 0; x = np.arange(lo, hi); w = np.clip(np.minimum((x - a + FE) / (2 * FE), (b + FE - x) / (2 * FE)), 0, 1); w = np.where((a == 0) & (x < FE), 1, w); w = np.maximum(w, 1e-3)[None, :, None]; OUT[:, lo:hi] += t * w; WT[:, lo:hi] += w
    im = np.where(WT > 0, OUT / np.maximum(WT, 1e-6), 22).clip(0, 255).astype("u1"); return im, [[round(float(S[a]), 1), round(float(S[b - 1]), 1), CAM[i]["id"]] for i, a, b in runs]
im, used = (old["im"], json.loads(str(old["used"]))) if again else make(); again or np.savez(RAW, im=im, used=json.dumps(used), key=KEY); pins = sorted(PIN.get(side, []), key=lambda p: p[1])
if pins:                                                   # map metres -> picture metres; the same shift goes on past the first and last pin
    a, b = np.array(pins).T; src_ = np.interp(S, np.r_[b[0] - 500, b, b[-1] + 500], np.r_[a[0] - 500, a, a[-1] + 500]); im = cv2.remap(im, np.repeat((src_ * PX)[None].astype("f4"), len(H), 0), np.repeat(np.arange(len(H), dtype="f4")[:, None], n, 1), cv2.INTER_LINEAR, borderValue=(28, 24, 22))
flip = side == "right"                 # seen from the road: on the left side metres run left to right, on the right side right to left
im = im[:, ::-1] if flip else im; X = lambda s: (n - 1 - s * PX) if flip else s * PX
chk = im.copy(); ground = int((TOP + 1.4) * PX)
OSM = [o for o in (json.load(open(D + "fronts.json")).get("in_osm", []) if os.path.exists(D + "fronts.json") else []) if o["what"] == "building" and o["side"] == side and o["to_m"] - o["from_m"] > 8]
for o in OSM: xa, xb = sorted((X(o["from_m"]), X(o["to_m"]))); cv2.rectangle(chk, (int(xa), 60), (int(xb), len(H) - 60), (235, 235, 235), 2); cv2.putText(chk, "in OSM", (int(xa) + 8, 95), 0, .9, (235, 235, 235), 2)      # white: a rough ruler, whole metres
for f in F:
    a, b = f["w"]; xa, xb = sorted((X(a), X(b))); lv = f["properties"]["building:levels"]; cv2.rectangle(chk, (int(xa), 0), (int(xb), len(H) - 1), (60, 220, 255), 2); cv2.putText(chk, f"{f['properties']['id']} {lv}{'' if f['properties']['levels_sure'] else '?'}", (int(xa) + 8, 40), 0, 1.1, (60, 220, 255), 3)
raw = lambda s: float(np.interp(s, S, src_)) if pins else s
for s in range(0, int(G.L), 10) if pins else []: cv2.putText(chk, f"{raw(s):.1f}", (int(X(s)) - 24, len(H) - 40), 0, .7, (255, 190, 60), 2)      # blue: metres before the pins of the walls
for s in range(0, int(G.L), 10): cv2.putText(chk, str(s), (int(X(s)) - 14, len(H) - 8), 0, .7, (255, 255, 255), 2); cv2.line(chk, (int(X(s)), len(H) - 34), (int(X(s)), len(H) - 28), (255, 255, 255), 2)
[os.remove(f) for f in glob.glob(WD + f"look/{side}_*.jpg")]
for k, s in enumerate(range(0, int(G.L), 70)): a, b = sorted((int(X(s)), int(X(min(s + 80, G.L))))); cv2.imwrite(WD + f"look/{side}_{s:03d}.jpg", cv2.resize(chk[:, max(0, a):b], None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 85])
cv2.imwrite(D + f"front_{side}_check.jpg", cv2.resize(chk, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 75])
from PIL import Image                                      # for the page: tiles of the picture without the boxes, cropped to what is seen
os.makedirs(D + "front", exist_ok=True); top = int(np.argmax((im.std(1).max(1) > 6))); [os.remove(f) for f in glob.glob(D + f"front/{side}_*.webp")]; TW = 2000
for k, x in enumerate(range(0, n, TW)): Image.fromarray(im[top:, x:x + TW, ::-1]).save(D + f"front/{side}_{k}.webp", quality=72, method=6)
json.dump(dict(side=side, px=PX, w=n, h=len(H) - top, tile=TW, flip=flip, line=[[round(v, 7) for v in lonlat(*G._at(s)[:2])] for s in range(0, int(G.L) + 2)], photos=used), open(D + f"front/{side}.json", "w")); print(f"{side}: {n / PX:.0f} m, {len(used)} pieces of photos, {len(pins)} pins")
