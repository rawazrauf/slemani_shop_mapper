"""Move the shops still waiting for upload just inside the building they belong to (2 m behind its front). Run after build_strip.py and buildings.py."""
import json, buildings as B
for p, q in (("shop_mapper/buildings.json", "shop_mapper/data.json"), ("shop_mapper/south/buildings.json", "shop_mapper/south/data.json")):
    D = json.load(open(p)); G = json.load(open(q)); n = 0
    for s in G["shops"]:
        if s.get("done") or s.get("node"): continue
        for b in D["b"]:
            R = D["runs"][b["k"]]; (u0, u1), (x0, x1) = [R["w"][i] for i in b["w"]], [R["x"][i] for i in b["w"]]
            if min(x0, x1) <= s["x"] < max(x0, x1):
                u = u0 + (s["x"] - x0) / (x1 - x0) * (u1 - u0); u = min(max(u, u0 + .7), u1 - .7); o = B.np.array([R["o"][1] * B.KX, R["o"][0] * B.KY]); e = B.np.array(R["e"]); nv = B.np.array([-e[1], e[0]]) * D["side"]; pt = o + e * u + nv * (b["v"] + 2); s["ll"] = [round(float(pt[1]) / B.KY, 7), round(float(pt[0]) / B.KX, 7)]; n += 1; break
    json.dump(G, open(q, "w"), ensure_ascii=False, separators=(",", ":")); print(q, "moved", n, "of", len(G["shops"]))
