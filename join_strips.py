#!/usr/bin/env python3
"""Join two street pictures of the same side: python3 join_strips.py south_aug 19195 south_oct 480 south3d   (left part up to x, right part from x)"""
import json, pickle, sys
import cv2, numpy as np
A, xa, B, xb, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
a, b = (cv2.imread(f"strip/{n}.png") for n in (A, B)); im = np.hstack([a[:, :xa], b[:, xb:]]); cv2.imwrite(f"strip/{OUT}.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
ja, jb = (json.load(open(f"strip/{n}.json")) for n in (A, B)); sh = xa - xb; lo = lambda L: [[p, min(q, xa), *r] for p, q, *r in L if p < xa]; hi = lambda L: [[max(p, xb) + sh, q + sh, *r] for p, q, *r in L if q > xb]
json.dump(dict(ja, w=im.shape[1], own=lo(ja["own"]) + hi(jb["own"]), gaps=lo(ja["gaps"]) + hi(jb["gaps"])), open(f"strip/{OUT}.json", "w"))
P, Q = (pickle.load(open(f"strip/{n}.pkl", "rb")) for n in (A, B))
for p in Q:
    p["x0"] += sh
    if "span" in p: p["span"] = [v + sh for v in p["span"]]
for L, l, r in ((P, 0, xa), (Q, xa, im.shape[1])):
    for p in L: e = p["x0"] + p["dir"] * (p["sb"] - p["sa"]) * ja["px"]; a_, b_ = p.get("span", [-1e9, 1e9]); p["span"] = [max(l, a_, min(p["x0"], e)), min(r, b_, max(p["x0"], e))]
pickle.dump([p for p in P + Q if p["span"][1] > p["span"][0]], open(f"strip/{OUT}.pkl", "wb")); print(im.shape)
