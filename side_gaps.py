"""Where are shop signs that no side-facing drive has filmed? For each Mapillary store sign: is there a passenger- or driver-window photo within 30 m that looks at it (within 35 degrees)? Needs the same files as plan_roads.py. Makes data/side_gaps.json."""
import collections, datetime as dt, json, math, sys
import numpy as np
from scipy.spatial import cKDTree
KX, KY = 111320 * math.cos(math.radians(35.56)), 110950
R = json.load(open("data/city_road_tags.json")); S = json.load(open("data/city_store_signs.json")); I = json.load(open("/tmp/city_images.json")); g = collections.defaultdict(list)
for lo, la, c, t, a, s, q in I:
    if a is not None: g[s].append((t, lo * KX, la * KY, a))
side = []
for s, L in g.items():
    L.sort(); o = []
    for p, q in zip(L, L[3:]):
        dx, dy = q[1] - p[1], q[2] - p[2]
        if 4 < math.hypot(dx, dy) < 60 and q[0] - p[0] < 20000: o.append((p[3] - math.degrees(math.atan2(dx, dy))) % 360)
    if len(o) < 5: continue
    z = np.exp(1j * np.radians(o)).mean(); a = math.degrees(np.angle(z)) % 360
    if abs(z) >= .6 and (45 <= a < 135 or 225 <= a < 315): side += L
side = np.array(side); T = cKDTree(side[:, 1:3]); X = np.array([(s[0] * KX, s[1] * KY) for s in S]); seen = np.zeros(len(S), bool)
for n, L in enumerate(T.query_ball_point(X, 30)):
    if not L: continue
    d = X[n] - side[L, 1:3]; b = np.degrees(np.arctan2(d[:, 0], d[:, 1])); e = np.abs((b - side[L, 3] + 180) % 360 - 180); seen[n] = (e < 35).any()
print("side photos", len(side), "store signs", len(S), "filmed side-on", int(seen.sum()), f"{seen.mean():.0%}")
P, W = [], []
for n, r in enumerate(R):
    if r["t"]["highway"] == "service" or r["t"]["highway"].endswith("_link"): continue
    for a, b in zip(r["g"], r["g"][1:]):
        k = max(1, int(math.dist((a[0] * KX, a[1] * KY), (b[0] * KX, b[1] * KY)) // 4))
        for j in range(k): P.append(((a[0] + (b[0] - a[0]) * j / k) * KX, (a[1] + (b[1] - a[1]) * j / k) * KY)); W.append(n)
D, J = cKDTree(P).query(X, distance_upper_bound=35); key = lambda r: r["t"].get("name:en") or r["t"].get("name") or f"way {r['id']}"; c = collections.defaultdict(lambda: [0, 0, [], set()])
for n in range(len(S)):
    if D[n] < 35:
        r = R[W[J[n]]]; k = key(r); c[k][0] += 1; c[k][1] += not seen[n]; c[k][3].add(r["id"])
        if not seen[n]: c[k][2].append(S[n][:2])
o = sorted(c.items(), key=lambda x: -x[1][1])
for k, v in o[:22]: m = np.median(np.array(v[2]), 0) if v[2] else (0, 0); print(k, "| signs", v[0], "| not filmed side-on", v[1], f"{v[1] / v[0]:.0%}", "| centre", round(float(m[1]), 5), round(float(m[0]), 5), "| ways", len(v[3]))
for k in c:
    if "39" in k and ("Jamal" in k or "Road 39" in k) or k in ("way 599336210", "way 302565800"): print("check", k, c[k][:2])
json.dump([{"road": k, "signs": v[0], "missing": v[1], "ways": sorted(v[3]), "points": v[2]} for k, v in o if v[1]], open("data/side_gaps.json", "w"), ensure_ascii=False)
