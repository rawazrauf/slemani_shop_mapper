#!/usr/bin/env python3
"""Completeness check for a strip joined from solved dashcam drives (join_strips.py): Mapillary's store signs with no shop label nearby.

  python3 check_signs_far.py road39_south south3d data/mly_store_detections_south.json   -> strip/unlabelled.jpg

Each outline is carried onto the street picture through the solved camera of its photo. Outlines only: nothing is read."""
import base64, importlib, json, sys
import cv2, numpy as np, pickle, mapbox_vector_tile as mvt
import ortho
W = importlib.import_module("walk." + sys.argv[1]); NAME = sys.argv[2]; D = json.load(open(sys.argv[3])); im = cv2.imread(f"strip/{NAME}.png"); PCS = pickle.load(open(f"strip/{NAME}.pkl", "rb")); B = []; used = set()
for P in PCS:
    M = P["M"]; lo, hi = P["span"]
    for k, n in enumerate(M.names):
        i = n[4:-4]
        if not D.get(i) or not P["sa"] - 14 <= M.sc[k] <= P["sb"] + 14: continue
        s = np.arange(M.sc[k] - 17, M.sc[k] + 17, .08); h = np.arange(-2.4, 9.2, .08); U, V, z = M.project(k, M.surf(s, h)); used.add(i)
        for d in D[i]:
            lay = list(mvt.decode(base64.b64decode(d["g"])).values())[0]
            for f in lay["features"]:
                g = f["geometry"]; p = np.array(g["coordinates"][0] if g["type"] == "Polygon" else max((q[0] for q in g["coordinates"]), key=len), float) / lay["extent"]
                (x0, y0), (x1, y1) = p.min(0), p.max(0); x0, x1, y0, y1 = x0 * M.PW, x1 * M.PW, (1 - y1) * M.PH, (1 - y0) * M.PH; q = []
                for u, v in ((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)):
                    e = np.abs(U - u) + np.abs(V - v) + 1e4 * (z <= 0); a, b = np.unravel_index(e.argmin(), e.shape)
                    q.append((P["x0"] + P["dir"] * (s[b] - P["sa"]) * ortho.PX, (ortho.H1 - h[a]) * ortho.PX) if e[a, b] < 70 else None)
                if q[0] and q[1]:
                    c = (q[0][0] + q[1][0]) / 2; ys = [t[1] for t in q if t]
                    if lo - 60 <= c <= hi + 60 and -40 < min(ys): B.append((i, [min(q[0][0], q[1][0]), min(ys), max(q[0][0], q[1][0]), max(ys)]))
print(len(used), "solved photos with store signs;", len(B), "signs on the picture")
S = [(s[0], s[1] or s[0], s[4], s[5]) for s in W.S]; on = lambda b, s, mx, my: b[0] - mx <= s[2] <= b[2] + mx and b[1] - my <= s[3] <= b[3] + my
hit = [s for s in S if any(on(b, s, 90, 70) for _, b in B)]; print(len(hit), "of", len(S), "labelled shops have one; without:", [s[1] for s in S if s not in hit])
G = []
for i, b in sorted((x for x in B if not any(on(x[1], s, 60, 45) for s in S) and x[1][2] - x[1][0] > 45), key=lambda x: x[1][0]):
    for g in G:
        if b[0] < g[0][2] and b[2] > g[0][0] and b[1] < g[0][3] and b[3] > g[0][1] and max(b[2], g[0][2]) - min(b[0], g[0][0]) < 700: g[0][:] = [min(g[0][0], b[0]), min(g[0][1], b[1]), max(g[0][2], b[2]), max(g[0][3], b[3])]; g[1].add(i); break
    else: G.append([list(b), {i}])
T = []; MIN = int(sys.argv[4]) if len(sys.argv) > 4 else 1; G = [g for g in G if len(g[1]) >= MIN]   # optional: only signs seen in at least this many photos
for b, n in G:
    m = (b[0] + b[2]) / 2; w = max(560, (b[2] - b[0]) * 1.5); l = int(max(0, m - w / 2)); q = im[:, l:int(l + w)].copy(); cv2.rectangle(q, (int(b[0] - l), int(max(2, b[1]))), (int(b[2] - l), int(min(810, b[3]))), (0, 0, 255), 5)
    q = cv2.resize(q, (300, int(q.shape[0] * 300 / q.shape[1])), interpolation=cv2.INTER_AREA)[:420]; o = np.zeros((440, 306, 3), "u1"); o[:q.shape[0], :300] = q; cv2.putText(o, f"x{int(m)} y{int((b[1]+b[3])/2)} n{len(n)}", (4, 434), 0, .55, (0, 255, 255), 1); T.append(o)
while len(T) % 7: T.append(np.zeros((440, 306, 3), "u1"))
R = [np.hstack(T[k:k + 7]) for k in range(0, len(T), 7)]; print(len(G), "places without a label")
for k in range(0, len(R), 4): cv2.imwrite(f"strip/unlabelled{k // 4 or ''}.jpg", np.vstack(R[k:k + 4]), [1, 88])
