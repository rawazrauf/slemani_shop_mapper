"""Draft building outlines for Road 39 -> shop_mapper/buildings.json and shop_mapper/south/buildings.json.
Each block gets one straight axis (u along the road, v away from it), so neighbours share walls and every corner is square. Widths: street picture. Depths: roofs in Bing. Ground position: roof moved back by its lean."""
import json, math, importlib, sys, numpy as np
B = importlib.import_module("walk.road39_buildings"); F = importlib.import_module("walk.road39_fronts")
KX, KY = 111320 * math.cos(math.radians(35.56)), 110950
for f in json.load(open("data/pilot_road_39.geojson"))["features"]:
    if f["properties"]["direction"] == "eastbound": P = [(x * KX, y * KY) for x, y in f["geometry"]["coordinates"]]
P = P + [(x * KX, y * KY) for x, y in ([45.4075072, 35.566777], [45.4076056, 35.5666978], [45.4077688, 35.5665643])]
def at(s, c):                                              # metres along and across the eastbound line -> metres east, north
    s0 = 0
    for n, (a, b) in enumerate(zip(P, P[1:])):
        L = math.dist(a, b)
        if s0 + L >= s or n == len(P) - 2: t = (s - s0) / L; ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; return np.array([a[0] + t * (b[0] - a[0]) - uy * c, a[1] + t * (b[1] - a[1]) + ux * c])
        s0 += L
def along(mod, fl):                                        # strip x -> s, pinned at the side streets
    ST = sorted((x, a) for a, x, _ in importlib.import_module("walk." + mod).STREETS); K = np.median([a - fl * x / 70 for x, a in ST]); r = [a - (fl * x / 70 + K) for x, a in ST]
    return lambda x: float(fl * x / 70 + K + np.interp(x, [q[0] for q in ST], r))
def roof_s(sd, fl):                                        # strip x -> s of the roof edge in Bing
    fit = json.load(open("data/road39_roof_fit.json")); A = along("road39_north" if fl > 0 else "road39_south", fl); ks = sorted((int(k[1:]), [v[0], 1.0, B.T_FIX[k]] if k in B.T_FIX else v) for k, v in fit.items() if k[0] == sd)
    def f(x): a = A(x); r = [v for k, v in ks if k <= a + 2]; m, k, t = r[-1] if r else (0, 1, -1.6); return (a - m) * k + m + t
    return f
def side(sd):
    G = json.load(open("shop_mapper/data.json" if sd == "N" else "shop_mapper/south/data.json"))["blocks"]; blk = lambda x: next(i + 1 for i, q in enumerate(G) if q["a"] <= x < q["b"])
    fl = 1 if sd == "N" else -1; T = roof_s(sd, fl); tab = B.NORTH if fl > 0 else B.SOUTH; rows = []; fr = list(F.NORTH if fl > 0 else F.SOUTH)
    if fl < 0: b, s = [next(q for q in fr if q[0] == n) for n in ("beige", "Sam")]; fr[fr.index(b)] = ("beige + Sam", b[1], s[2], 1); fr.remove(s)
    else: i = next(i for i, q in enumerate(fr) if q[0] == "Kebab"); fr.insert(i, ("Villa", fr[i - 1][2], fr[i][1], 0))   # the house between two shops, seen only over its wall
    for n, x0, x1, sure in fr:
        if n not in tab: continue
        dep, back, kind, note = tab[n]; lv = B.FLOORS.get(n, ""); new = B.NEW in note; k = blk((x0 + x1) / 2); end = B.DEEP.get(n, B.BACK[sd][k])
        first = min(10, max(1.5, (B.FRONT[sd] + back - B.ROOF[sd][n]) * fl)) if n in B.ROOF[sd] else 7                 # lean as first read, from the front edge
        r = B.FLOOR_LEAN * (lv or 2); o = 0
        if n in B.ROOF[sd] and not new:
            rear, face = back + dep - fl * first, B.FRONT[sd] * 0 + back - fl * first; q = fl * (end - rear); r = q if abs(q - r) <= 2.5 else r      # lean that puts the back edge on the line, if the floor count allows it
            o = back - fl * r - face; o = o if -3 <= o <= 3.5 else 0                                                     # how far the upper floors stick out over the pavement; only for drawing on the roofs
        a, b = sorted(B.S_EDGE[n]) if fl < 0 and n in B.S_EDGE else sorted((T(x0), T(x1))); d = -first * B.LEAN[0] / -B.LEAN[1]; j, l = B.NUDGE.get(n, (0, 0))
        note = " ".join(x for x in (f"The satellite shows this roof running about {end - B.BACK[sd][k]:.0f} m past the block's back line." if n in B.DEEP else "", f"The satellite shows this roof ending about {B.SHORT[n]} m short of the block's back line. Check the back edge." if n in B.SHORT else "", note) if x) or ("" if sure else "One side edge was hidden in the photos, so check the width.")
        rows.append(dict(n=n, k=k, a=a + d + j, b=b + d + l, v0=back, dep=end - back, r=round(r, 1), o=round(o, 1), own=int(n in B.DEEP), kind="retail" if n in B.RETAIL else kind, lv=lv, note=note, sure=sure, x=[x0, x1]))
    rows.sort(key=lambda r: r["a"]); runs = {}
    for r in rows: runs.setdefault(r["k"], []).append(r)                     # one straight axis for each block of the page
    out = []; bl = []
    for k, L in sorted(runs.items()):
        s = np.linspace(L[0]["a"], L[-1]["b"], 60); pts = np.array([at(v, fl * B.FRONT[sd]) for v in s]); m = pts.mean(0); e = np.linalg.svd(pts - m)[2][0]; e = e if e @ (pts[-1] - pts[0]) > 0 else -e; res = np.abs((pts - m) @ np.array([-e[1], e[0]])).max(); nv = np.array([-e[1], e[0]]) * fl
        us = lambda v: float((at(v, fl * B.FRONT[sd]) - m) @ e); w = []; xs = {}
        for i, r in enumerate(L):
            a, b = us(r["a"]), us(r["b"])
            touch = i and min(abs(p - q) for p in r["x"] for q in L[i - 1]["x"]) < 100        # neighbours in the street picture always share a wall
            if w and (touch or abs(a - w[-1]) < 2.2 or a < w[-1]): w[-1] = (a + w[-1]) / 2; r["w0"] = len(w) - 1          # party wall
            else: w.append(a); r["w0"] = len(w) - 1
            w.append(b); r["w1"] = len(w) - 1
            lo, hi = r["x"] if fl > 0 else r["x"][::-1]; xs.setdefault(r["w0"], []).append(lo); xs.setdefault(r["w1"], []).append(hi)
        out.append(dict(o=[round(m[1] / KY, 8), round(m[0] / KX, 8)], e=[round(float(e[0]), 6), round(float(e[1]), 6)], w=[round(v, 2) for v in w], x=[round(sum(xs[i]) / len(xs[i])) for i in range(len(w))], id=sd.lower() + str(k), r=round(float(np.median([q["r"] for q in L])), 1), bk=B.BACK[sd][k])); print(sd, "block", k, len(L), "buildings, front line bends", round(float(res), 2), "m; gaps", [round(w[c] - w[c - 1], 1) for c in range(1, len(w)) if not any(q["w0"] <= c - 1 and c <= q["w1"] for q in L)])
        for r in L: bl.append(dict(id=("B" if fl > 0 else "C") + str(r["x"][0]), n=r["n"], k=len(out) - 1, w=[r["w0"], r["w1"]], v=r["v0"], d=r["dep"], r=r["r"], o=r["o"], own=r["own"], t=r["kind"], lv=r["lv"], note=r["note"], sure=r["sure"], x=r["x"], q=int(r["n"] in B.FLOORS_UNSURE), lo=B.FLOORS_V1.get(r["n"], ""), way=B.MOVE.get(r["n"], [0])[0], osm=B.IN_OSM.get(r["n"], 0)))
    for n, run, u0, u1, x0, x1, v0, v1, kind, lv, q, note in B.EXTRA[sd]:       # placed by hand in the block's frame
        k = next(i for i, R in enumerate(out) if R["id"] == run); R = out[k]; wi = []
        for u, x in ((u0, x0), (u1, x1)):
            i = next((i for i, w in enumerate(R["w"]) if abs(w - u) < .3), None)
            if i is None: i = len(R["w"]); R["w"].append(u); R["x"].append(x)
            wi.append(i)
        bl.append(dict(id=("B" if fl > 0 else "C") + str(min(x0, x1)), n=n, k=k, w=wi, v=v0, d=round((v1 or R["bk"]) - v0, 1), r=B.FLOOR_LEAN * lv, o=0, own=int(v1 is not None), t=kind, lv=lv, note=note, sure=0, x=sorted([x0, x1]), q=q, lo="", way=0, osm=0, av=1))
    A = along("road39_north" if fl > 0 else "road39_south", fl); W_ = json.load(open("shop_mapper/data.json" if sd == "N" else "shop_mapper/south/data.json"))["w"]
    rd = [[x, round(A(x) - (1.5 if fl > 0 else -1.5), 1)] for x in range(0, W_ + 700, 700)]                       # street picture -> metres along the road
    return dict(v=2, av=1, fv=2, rd=rd, side=fl, lean=round(B.LEAN[0] / -B.LEAN[1], 3), runs=out, b=bl)
def corners(D, b, roof=False):                             # outline in metres east, north
    R = D["runs"][b["k"]]; o = np.array([R["o"][1] * KX, R["o"][0] * KY]); e = np.array(R["e"]); nv = np.array([-e[1], e[0]]) * D["side"]; u0, u1 = R["w"][b["w"][0]], R["w"][b["w"][1]]; v0, v1 = b["v"], b["v"] + b["d"]
    if roof: u0 += D["lean"] * R["r"]; u1 += D["lean"] * R["r"]; v0 -= D["side"] * b["r"] + b["o"]; v1 -= D["side"] * b["r"]
    return [o + e * u + nv * v for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
if __name__ == "__main__":
    for sd, p in (("N", "shop_mapper/buildings.json"), ("S", "shop_mapper/south/buildings.json")):
        D = side(sd); O = json.load(open(f"data/v1/buildings_{'north' if sd == 'N' else 'south'}.json"))   # the first drafts, so the page can tell what he changed by hand before this version
        D["o1"] = dict(runs=[dict(id=q["id"], o=q["o"], e=q["e"], w=q["w"]) for q in O["runs"]], b=[{c: q[c] for c in ("id", "k", "w", "v", "d", "t", "lv", "lo")} for q in O["b"]])
        if sd == "N": D["line"] = [[s, *(round(float(q), 7) for q in (at(s, 0)[1] / KY, at(s, 0)[0] / KX))] for s in range(0, 1651, 10)]   # the eastbound line, metres along the road -> lat, lon
        json.dump(D, open(p, "w"), ensure_ascii=False, separators=(",", ":")); W = [D["runs"][b["k"]]["w"][b["w"][1]] - D["runs"][b["k"]]["w"][b["w"][0]] for b in D["b"]]; print(sd, len(D["b"]), "widths", round(min(W), 1), round(max(W), 1), [b["n"] for b, w in zip(D["b"], W) if w < 5 or w > 25])
