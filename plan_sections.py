"""Every road section of 250 to 500 m that starts and ends at a side street, for the whole of Slemani, with what matters for mapping its shops.
Needs data/city_road_tags.json, data/city_store_signs.json, data/city_buildings.json.gz and /tmp/city_images.json (city_scan.py). Writes /tmp/sections.pkl and prints the best."""
import collections, datetime as dt, gzip, json, math, pickle, sys
import numpy as np
from scipy.spatial import cKDTree
KX, KY = 111320 * math.cos(math.radians(35.56)), 110950; ME = "1706645850736221"; LMIN, LMAX = 250, 505
xy = lambda lo, la: (lo * KX, la * KY)
R = [r for r in json.load(open("data/city_road_tags.json")) if r["t"]["highway"] != "service" and not r["t"]["highway"].endswith("_link")]
nm = lambda t: t.get("name:en") or t.get("name") or t.get("ref") or ""
# 1 roads -> strokes: ways joined where the road carries straight on
use = collections.defaultdict(list)
for k, r in enumerate(R):
    r["p"] = [xy(*q) for q in r["g"]]
    for j, q in enumerate(map(tuple, r["g"])): use[q].append((k, j))
seg = []                                                   # pieces between junctions
for k, r in enumerate(R):
    cut = [0] + [j for j in range(1, len(r["g"]) - 1) if len(use[tuple(r["g"][j])]) > 1] + [len(r["g"]) - 1]
    for a, b in zip(cut, cut[1:]):
        if b > a: seg.append((k, a, b))
def bear(k, i, j): p, q = R[k]["p"][i], R[k]["p"][j]; return math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))
ends = collections.defaultdict(list)
for n, (k, a, b) in enumerate(seg):
    ends[tuple(R[k]["g"][a])].append((n, 0, bear(k, a, a + 1))); ends[tuple(R[k]["g"][b])].append((n, 1, bear(k, b, b - 1)))   # bearing going away from the junction
nxt = {}; ow = lambda k: R[k]["t"].get("oneway") in ("yes", "1", "-1") or R[k]["t"].get("junction") == "roundabout"
for q, L in ends.items():
    c = []
    for i in range(len(L)):
        for j in range(i):
            d = abs((L[i][2] - L[j][2]) % 360 - 180); ki, kj = seg[L[i][0]][0], seg[L[j][0]][0]
            if L[i][0] == L[j][0] or d > 40: continue
            if ow(ki) != ow(kj): d += 15
            if ow(ki) and ow(kj) and L[i][1] == L[j][1]: continue          # two one-way pieces that meet head on
            if "roundabout" in (R[ki]["t"].get("junction"), R[kj]["t"].get("junction")): continue
            same = nm(R[ki]["t"]) == nm(R[kj]["t"]); c.append((d - (20 if same else 0) + (0 if R[ki]["t"]["highway"] == R[kj]["t"]["highway"] else 12), i, j))
    used = set()
    for d, i, j in sorted(c):
        if i in used or j in used: continue
        used |= {i, j}; nxt[L[i][0], L[i][1]] = (L[j][0], L[j][1]); nxt[L[j][0], L[j][1]] = (L[i][0], L[i][1])
seen = set(); strokes = []
for n in range(len(seg)):
    if n in seen: continue
    cur = (n, 0); vis = {n}                                 # walk back to the start
    while cur in nxt and nxt[cur][0] not in vis: m, e = nxt[cur]; vis.add(m); cur = (m, 1 - e)
    chain = [cur]; seen.add(cur[0])
    while (chain[-1][0], 1 - chain[-1][1]) in nxt:
        m, e = nxt[chain[-1][0], 1 - chain[-1][1]]
        if m in seen: break
        chain.append((m, e)); seen.add(m)
    pts, ids, isow = [], [], 0
    for m, e in chain:
        k, a, b = seg[m]; g = R[k]["g"][a:b + 1]; g = g if e == 0 else g[::-1]
        pts += [tuple(q) for q in (g if not pts else g[1:])]; ids += [k] * (len(g) - 1); isow += (1 if e == 0 else -1) * (len(g) - 1) if ow(k) else 0
    if isow < 0: pts, ids = pts[::-1], ids[::-1]
    strokes.append({"g": pts, "w": ids, "ow": abs(isow) > .6 * len(ids)})
for i, s in enumerate(strokes):
    P = np.array([xy(*q) for q in s["g"]]); s["P"] = P; s["S"] = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s["i"] = i
strokes = [s for s in strokes if s["S"][-1] >= LMIN]
print(len(R), "roads,", len(strokes), "long enough")
# 2 everything else
S = np.array([(*xy(s[0], s[1]), s[2] or 0, s[3] or 0) for s in json.load(open("data/city_store_signs.json"))]); TS = cKDTree(S[:, :2])
C = json.load(gzip.open("data/city_buildings.json.gz")); shoplike = lambda t: any(k in t for k in ("shop", "office", "craft", "healthcare", "tourism")) or t.get("amenity") in ("restaurant", "cafe", "fast_food", "pharmacy", "bank", "dentist", "clinic", "doctors", "bureau_de_change", "fuel", "hospital", "school", "kindergarten", "marketplace", "money_transfer", "bar", "ice_cream", "car_wash", "veterinary", "training", "language_school")
POI = [p for p in C["poi"] if shoplike(p[4])]; XP = np.array([xy(p[2], p[3]) for p in POI]); TP = cKDTree(XP)
def ringset(L, g):
    o = [np.array([xy(*q) for q in g(b)]) for b in L]; return o, cKDTree(np.array([q.mean(0) for q in o]))
OB, TO = ringset(C["osm"], lambda b: b[2]); MB, TM = ringset(C["open"], lambda b: b[3])
g = collections.defaultdict(list)
for lo, la, c, t, a, s, q in json.load(open("/tmp/city_images.json")):
    if c == ME and a is not None: g[s].append((t, lo * KX, la * KY, a, q or 0))
PH, SQ = [], []; mounts = collections.Counter()
for s, L in g.items():
    L.sort(); L = np.array(L); n = 3
    if len(L) < 8: continue
    d = L[n:, 1:3] - L[:-n, 1:3]; D = np.hypot(*d.T); ok = (D > 4) & (D < 90) & (L[n:, 0] - L[:-n, 0] < 20000)
    if ok.sum() < 5: continue
    mv = np.degrees(np.arctan2(d[:, 0], d[:, 1])); z = np.exp(1j * np.radians(L[:-n, 3][ok] - mv[ok])).mean(); a = math.degrees(np.angle(z)) % 360
    m = -1 if abs(z) < .6 else 0 if a < 45 or a > 315 else 1 if a < 135 else 3 if a >= 225 else 2; mounts[m] += 1
    if m in (0, 1, 3): PH.append(np.c_[L, np.full(len(L), m), np.full(len(L), len(SQ))]); SQ.append(s)
PH = np.vstack(PH); SIDE = PH[PH[:, 5] > 0]; FWD = PH[PH[:, 5] == 0]; T1, T0 = cKDTree(SIDE[:, 1:3]), cKDTree(FWD[:, 1:3]); print("drives by camera mount", dict(mounts), "side photos", len(SIDE))
def project(s, X):                                         # metres along and across (left positive) for points X, on stroke s
    P, SS = s["P"], s["S"]; A, B = P[:-1], P[1:]; d = B - A; L2 = (d ** 2).sum(1); best = np.full(len(X), 1e9); S0 = np.zeros(len(X)); C0 = np.zeros(len(X)); BR = np.zeros(len(X))
    for i in range(len(A)):
        if L2[i] < .01: continue
        t = ((X - A[i]) @ d[i]) / L2[i]; tc = np.clip(t, 0, 1); q = A[i] + tc[:, None] * d[i]; r = np.hypot(*(X - q).T); w = r < best
        cr = (d[i, 0] * (X[:, 1] - A[i, 1]) - d[i, 1] * (X[:, 0] - A[i, 0])) / math.sqrt(L2[i]); sg = np.where(cr >= 0, 1, -1)
        out = ((i == 0) & (t < 0)) | ((i == len(A) - 1) & (t > 1))
        best = np.where(w, r, best); S0 = np.where(w, SS[i] + tc * math.sqrt(L2[i]), S0); C0 = np.where(w, np.where(out, 999, sg * r), C0); BR = np.where(w, math.degrees(math.atan2(d[i, 0], d[i, 1])), BR)
    return S0, C0, BR
near = lambda T, s, r: sorted({i for l in T.query_ball_point(dens(s), r) for i in l})
def dens(s): n = max(2, int(s["S"][-1] // 15)); q = np.linspace(0, s["S"][-1], n); return np.c_[np.interp(q, s["S"], s["P"][:, 0]), np.interp(q, s["S"], s["P"][:, 1])]
node = {}                                                  # junction -> strokes through it
for s in strokes: [node.setdefault(q, set()).add(s["i"]) for q in s["g"]]
byi = {s["i"]: s for s in strokes}
AD = np.vstack([dens(s) for s in strokes]); AI = np.concatenate([[s["i"]] * len(dens(s)) for s in strokes]); AB = np.concatenate([np.degrees(np.arctan2(*np.gradient(dens(s), axis=0).T)) for s in strokes]); TA = cKDTree(AD)
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree
tree = STRtree([Polygon(q).buffer(0) for q in OB]); D2 = tree.query_nearest(np.array([Point(*q) for q in S[:, :2]]), max_distance=30, return_distance=True); SB = np.full(len(S), 99.); SB[D2[0][0]] = D2[1]   # metres from each sign to the nearest OSM building
out = []
for s in strokes:
    sg = near(TS, s, 95)
    if len(sg) < 25: continue                               # not a shopping street
    # the whole road: other carriageways and frontage roads that run alongside, each within 26 m of the next
    st = dens(s); sa = np.linspace(0, s["S"][-1], len(st)); I = [i for i in near(TA, s, 85) if AI[i] != s["i"]]; oL, oR = np.zeros(len(st)), np.zeros(len(st)); mem = collections.Counter()
    if I:
        so, co, bo = project(s, AD[I]); par = np.abs((AB[I] - bo + 90) % 180 - 90) < 18; so, co, ii = so[par], co[par], AI[np.array(I)[par]]
        for n, q in enumerate(sa):
            w = np.abs(so - q) < 12; c = sorted(zip(co[w], ii[w])); hi = lo = 0.
            for x, k in c:
                if x > hi and x - hi < 26: hi = x; mem[k] += 1
            for x, k in c[::-1]:
                if x < lo and lo - x < 26: lo = x; mem[k] += 1
            oL[n], oR[n] = hi, lo
    med = lambda v: np.array([np.median(v[max(0, i - 2):i + 3]) for i in range(len(v))]); oL, oR = med(oL), med(oR); L_ = lambda x: np.interp(x, sa, oL); R_ = lambda x: np.interp(x, sa, oR); fam = [s] + [byi[k] for k, n in mem.items() if n >= 3]; famw = {k for t in fam for k in t["w"]}
    # side streets, on both carriageways
    J = []
    for t in fam:
        for j, q in enumerate(t["g"]):
            for k, i in use[q]:
                r = R[k]
                if k in famw: continue
                for i2 in ([i + 1] if i + 1 < len(r["g"]) else []) + ([i - 1] if i else []):     # which side it leaves on: a point about 25 m up the side street
                    st = 1 if i2 > i else -1; i3, L = i2, math.dist(r["p"][i], r["p"][i2])
                    while L < 25 and 0 <= i3 + st < len(r["p"]): L += math.dist(r["p"][i3], r["p"][i3 + st]); i3 += st
                    (sx,), (cx,), _ = project(s, np.array([xy(*q)])); (s1,), (c1,), _ = project(s, np.array([r["p"][i3]])); gl, gr = float(L_(sx)), float(R_(sx))
                    if abs(cx) == 999 or abs(c1) == 999: continue
                    sd = "L" if c1 > gl + 8 else "R" if c1 < gr - 8 else None
                    if sd: J.append((round(float(sx), 1), sd, r["t"]["highway"], nm(r["t"]), r["id"]))
    J.sort(); JJ = []
    for j in J:
        if not any(j[1] == q[1] and abs(j[0] - q[0]) < 12 for q in JJ): JJ.append(j)
    if len(JJ) < 2: continue
    # signs, photos, buildings, shops on this road
    a, c, _ = project(s, S[sg][:, :2]); gl, gr = L_(a), R_(a); sR = (c < gr - 3) & (c > gr - 36); sL = (c > gl + 3) & (c < gl + 36); SG = [(a[m], S[sg][m][:, 2:], SB[sg][m], np.array(sg)[m]) for m in (sR, sL)]
    ph = near(T1, s, 80); X = SIDE[ph]; ph2 = []
    if len(ph) < 20: continue
    a, c, br = project(s, X[:, 1:3]); gl, gr = L_(a), R_(a); look = (X[:, 3] - br) % 360; on = (c > gr - 14) & (c < gl + 14); fR, fL = on & (np.abs(look - 90) < 40), on & (np.abs(look - 270) < 40)
    PHS = [(a[m], X[m][:, 0], X[m][:, 4], X[m][:, 6], np.where(k == 0, c[m] - gr[m], gl[m] - c[m]), np.array(ph)[m]) for k, m in enumerate((fR, fL))]
    fw = near(T0, s, 60); X0 = FWD[fw]; af, cf, bf = project(s, X0[:, 1:3]) if len(fw) else (np.array([]),) * 3; onf = (cf > R_(af) - 14) & (cf < L_(af) + 14) if len(fw) else np.array([], bool); FW = (af[onf], X0[onf][:, 0]) if len(fw) else (np.array([]), np.array([]))
    def fronts(T, L):                                      # stretches of building front on each side
        o = [[], []]
        for i in near(T, s, 115):
            a, c, _ = project(s, L[i]); m = np.abs(c) < 900
            if m.sum() < 3: continue
            gl, gr = float(L_(a[m].mean())), float(R_(a[m].mean())); lo, hi = a[m].min(), a[m].max()
            if hi - lo < 3 or hi - lo > 200: continue
            if c[m].max() < gr and gr - c[m].max() < 30: o[0].append((lo, hi, gr - c[m].max(), i))
            elif c[m].min() > gl and c[m].min() - gl < 30: o[1].append((lo, hi, c[m].min() - gl, i))
        return o
    FO, FM = fronts(TO, OB), fronts(TM, MB); pi = near(TP, s, 95)
    if pi: a, c, _ = project(s, XP[pi]); w = (c > R_(a) - 36) & (c < L_(a) + 36); PO = (a[w], np.array(pi)[w])
    else: PO = (np.array([]), np.array([], int))
    s.update(J=JJ, SG=SG, PHS=PHS, FW=FW, FO=FO, FM=FM, PO=PO, off=(sa, oL, oR), fam=[t["i"] for t in fam])
    out.append(s)
print(len(out), "roads with shops and side photos"); pickle.dump({"roads": out, "R": [{k: r[k] for k in ("id", "t", "g")} for r in R], "SIDE": SIDE, "FWD": FWD, "SQ": SQ, "POI": POI, "S": S}, open("/tmp/sections.pkl", "wb"))
