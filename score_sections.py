"""Second half of plan_sections.py: cut every shopping street at its side streets into sections of 250 to 500 m, measure and rank them. Reads /tmp/sections.pkl, writes /tmp/ranked.pkl."""
import collections, datetime as dt, pickle, sys
import numpy as np
D = pickle.load(open("/tmp/sections.pkl", "rb")); LMIN, LMAX = 250, 505; day = lambda t: dt.datetime.fromtimestamp(t / 1000, dt.UTC).date(); nm = lambda t: t.get("name:en") or t.get("name") or t.get("ref") or ""
byid = {r["id"]: r for r in D["R"]}; T26 = dt.datetime(2026, 6, 1, tzinfo=dt.UTC).timestamp() * 1000
def union(L, a, b):
    n = np.zeros(int(b - a) + 1, bool)
    for lo, hi, *_ in L:
        lo, hi = max(lo, a), min(hi, b)
        if hi > lo: n[int(lo - a):int(hi - a) + 1] = True
    return n
rows = []
for s in D["roads"]:
    J = s["J"]; E = s["S"][-1]; marks = sorted({j[0] for j in J}); P = []
    days = []
    for a, t, q, sq, dist, ix in s["PHS"]:
        dd = collections.defaultdict(list); [dd[day(x)].append(i) for i, x in enumerate(t)]; days.append({k: (np.sort(a[v]), np.array(v)) for k, v in dd.items()})
    for i, a in enumerate(marks):
        for b in marks[i + 1:]:
            L = b - a
            if L < LMIN: continue
            if L > LMAX: break
            m = {"s": s["i"], "a": a, "b": b, "len": L}; ok = True; m["side"] = []
            for k in (0, 1):
                sa, sv, sb, si = s["SG"][k]; w = (sa >= a) & (sa <= b); new = w & (sv[:, 1] >= T26); bins = np.arange(a + 2.5, b, 5); best = None; cand = []
                for d, (pa, v) in days[k].items():
                    z = pa[(pa >= a - 6) & (pa <= b + 6)]
                    if len(z) < 8: continue
                    j = np.clip(np.searchsorted(z, bins), 1, len(z) - 1); c = (np.minimum(np.abs(z[j] - bins), np.abs(z[j - 1] - bins)) <= 5).mean(); cand.append((d, float(c), len(z), v[(s["PHS"][k][0][v] >= a) & (s["PHS"][k][0][v] <= b)]))
                full = sorted([c for c in cand if c[1] >= .9], key=lambda c: c[0]); f = full[-1] if full else None
                al = s["PHS"][k]; z = np.sort(al[0][al[1] >= T26]); j = np.clip(np.searchsorted(z, bins), 1, max(1, len(z) - 1)) if len(z) > 1 else None
                uni = float((np.minimum(np.abs(z[j] - bins), np.abs(z[j - 1] - bins)) <= 5).mean()) if j is not None else 0.
                q = float(np.median(al[2][f[3]])) if f else 0.; fo, fm = union(s["FO"][k], a, b), union(s["FM"][k], a, b); anyb = fo | fm
                inb = lambda F: sum(min(h, b) - max(l, a) > .5 * (h - l) for l, h, *_ in F)
                m["side"].append(dict(onb=int((new & (sb <= 6)).sum()), sidx=si[w], signs=int(w.sum()), new=int(new.sum()), date=f[0] if f else None, passes=len(full), cov26=uni, q=q, n=f[2] if f else 0, dist=float(np.median(al[4][f[3]])) if f else None, front=float(anyb.mean()), osmf=float(fo.sum() / max(1, anyb.sum())), osmb=inb(s["FO"][k]), openb=inb(s["FM"][k]), J=[x for x in J if x[1] == "RL"[k] and a - 5 <= x[0] <= b + 5], days=sorted((str(c[0]), round(c[1], 2), c[2]) for c in cand)))
            fa, ft = s["FW"]; w = (fa >= a) & (fa <= b); m["fwd"] = day(ft[w].max()) if w.any() else None; pa, pi = s["PO"]; m["poi"] = [int(x) for x in pi[(pa >= a) & (pa <= b)]]
            ways = collections.Counter(); 
            for j in range(len(s["w"])):
                mid = (s["S"][j] + s["S"][j + 1]) / 2
                if a <= mid <= b: ways[s["w"][j]] += s["S"][j + 1] - s["S"][j]
            m["name"] = next((nm(D["R"][k]["t"]) for k, _ in ways.most_common() if nm(D["R"][k]["t"])), "") if ways else ""; m["ways"] = [D["R"][k]["id"] for k, _ in ways.most_common()]; m["hw"] = D["R"][ways.most_common(1)[0][0]]["t"]["highway"] if ways else ""; m["off"] = [float(np.median(np.interp(np.arange(a, b, 10), s["off"][0], v))) for v in s["off"][1:]]; m["dual"] = m["off"][0] - m["off"][1] > 4
            mid = (a + b) / 2; m["c"] = (float(np.interp(mid, s["S"], s["P"][:, 0])), float(np.interp(mid, s["S"], s["P"][:, 1]))); rows.append(m)
print(len(rows), "sections"); pickle.dump(rows, open("/tmp/rows.pkl", "wb"))
