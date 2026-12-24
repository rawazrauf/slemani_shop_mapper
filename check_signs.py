#!/usr/bin/env python3
"""Completeness check: which of Mapillary's store signs (mly_signs.py) have no shop label on the street picture yet?

  python3 check_signs.py road39_north westbound west3d <COLMAP work dir>   -> strip/unlabelled.jpg

Mapillary outlines are carried onto the picture through the solved camera of each photo. Many hits are second signs, building names or
adverts, and some shops have closed since, so check every hit in the newest dashcam photos before adding it. Outlines only: nothing is read."""
import base64, importlib, json, os, sys
import cv2, numpy as np, mapbox_vector_tile as mvt
from convert_xy import Conv
W = importlib.import_module("walk." + sys.argv[1]); c = Conv(sys.argv[2], sys.argv[3], sys.argv[4] + "/img"); nm = {n[4:-4]: int(n[:3]) for n in os.listdir(sys.argv[4] + "/img")}; B = []
for iid, L in json.load(open("data/mly_store_detections.json")).items():
    for d in L if iid in nm else []:
        lay = list(mvt.decode(base64.b64decode(d["g"])).values())[0]
        for f in lay["features"]:
            g = f["geometry"]; p = np.array(g["coordinates"][0] if g["type"] == "Polygon" else max((q[0] for q in g["coordinates"]), key=len), float) / lay["extent"]
            (x0, y0), (x1, y1) = p.min(0), p.max(0); x0, x1, y0, y1 = x0 * 2048, x1 * 2048, (1 - y1) * 1536, (1 - y0) * 1536; m = ((x0 + x1) / 2, (y0 + y1) / 2)
            q = [c.photo(nm[iid], *a) for a in ((x0, m[1]), (m[0], max(y0, 1)), (x1, m[1]), (m[0], y1))]
            if all(q): B.append((nm[iid], [min(q[0][0], q[2][0]), min(q[1][1], q[3][1]), max(q[0][0], q[2][0]), max(q[1][1], q[3][1])]))
S = [(s[0], s[1] or s[0], s[4], s[5], s[6]) for s in W.S]; on = lambda b, s, mx, my: b[0] - mx <= s[2] <= b[2] + mx and b[1] - my <= s[3] <= b[3] + my
vis = [s for s in S if not s[4].get("new") and not s[4].get("dash")]; print(len(B), "signs on the picture;", sum(any(on(b, s, 70, 60) for _, b in B) for s in vis), "of", len(vis), "labelled shops have one")
G = []
for i, b in sorted((x for x in B if not any(on(x[1], s, 60, 45) for s in S) and x[1][2] - x[1][0] > 55), key=lambda x: x[1][0]):
    for g in G:
        if b[0] < g[0][2] and b[2] > g[0][0] and b[1] < g[0][3] and b[3] > g[0][1] and max(b[2], g[0][2]) - min(b[0], g[0][0]) < 700: g[0][:] = [min(g[0][0], b[0]), min(g[0][1], b[1]), max(g[0][2], b[2]), max(g[0][3], b[3])]; g[1].add(i); break
    else: G.append([list(b), {i}])
im = cv2.imread(f"strip/{sys.argv[3]}.png"); T = []
for b, n in G:
    m = (b[0] + b[2]) / 2; w = max(640, (b[2] - b[0]) * 1.5); l = int(max(0, m - w / 2)); q = im[:, l:int(l + w)].copy(); cv2.rectangle(q, (int(b[0] - l), int(max(2, b[1]))), (int(b[2] - l), int(min(810, b[3]))), (0, 0, 255), 5)
    q = cv2.resize(q, (330, int(q.shape[0] * 330 / q.shape[1])), interpolation=cv2.INTER_AREA)[:410]; o = np.zeros((430, 336, 3), "u1"); o[:q.shape[0], :330] = q; cv2.putText(o, f"x{int(m)}  {len(n)} photos", (4, 424), 0, .6, (255, 255, 255), 2); T.append(o)
while len(T) % 8: T.append(np.zeros((430, 336, 3), "u1"))
cv2.imwrite("strip/unlabelled.jpg", np.vstack([np.hstack(T[k:k + 8]) for k in range(0, len(T), 8)])); print(len(G), "places without a label -> strip/unlabelled.jpg")
