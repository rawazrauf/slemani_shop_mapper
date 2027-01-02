#!/usr/bin/env python3
"""Where did the preparing go wrong? Compares the versions of a section's lists, first try to last:
  python3 compare_steps.py 205                          the versions in data/s205/log.jsonl, then the files as they are now (after our check)
  python3 compare_steps.py 205 step1.zip step2.zip ...  the same from zips kept by hand, for a section without a log
Nothing is written. A change is not always a mistake: look at the sign before blaming the tool."""
import json, re, sys, zipfile
if len(sys.argv) < 2: sys.exit(__doc__)
sid = "s" + sys.argv[1].lstrip("sS").zfill(3); D = f"data/{sid}/"; LISTS = "read.json", "buildings_read.json", "shops_checked.json", "outline.json", "pins.json"
V = []                                                     # (name of the version, {file: text})
if len(sys.argv) > 2:
    for z in sys.argv[2:]:
        with zipfile.ZipFile(z) as Z: V.append((z.split("/")[-1], {f: Z.read(D + f).decode("utf-8", "replace") for f in LISTS if D + f in Z.namelist()}))
else:
    try: R = [json.loads(x) for x in open(D + "log.jsonl", encoding="utf-8") if x.strip()]
    except OSError: sys.exit(f"{sid} has no log.jsonl. Give the zips instead.")
    for k, x in enumerate(R, 1):
        V.append((f"run {k}", x["files"])); bad = [n for n, t in x["checks"].items() if not t.startswith("ok")]
        print(f"run {k:2} {'new chat' if x['minutes'] is None else str(x['minutes']) + ' min'}  next step {x['next']}  " + (f"check not passed: {', '.join(bad)}" if bad else "checks passed") + (f"  changed: {', '.join(x['files'])}" if x["files"] else ""))
        for n in bad: print("      " + "\n      ".join(l[:200] for l in x["checks"][n].split("\n") if re.match(r"\W*(WRONG|LOOK|RESULT)", l)))
now = {}
for f in LISTS:
    try: now[f] = open(D + f, encoding="utf-8").read()
    except OSError: pass
V.append(("now, after our check", now))
def parts(f, t):
    """One entry for each shop, sign or building, whatever the file."""
    J = json.loads(t)
    if f == "outline.json":
        P = {f"{b['side']} {b['no']}": {"own outline": b} for b in J.get("own", []) if isinstance(b, dict) and "no" in b}
        for k, b in enumerate(J.get("blocks", [])): P[f"{b['side']} block {'-'.join(map(str, b['buildings'][:1] + b['buildings'][-1:]))}"] = b
        return {**P, **{k: {k: J[k]} for k in ("lean", "guess", "reshape", "wrong_osm", "open") if k in J}}
    if isinstance(J, dict): return {k: {k: v} for k, v in J.items()}
    return {str(r.get("id") or (f"#{r['no']}" if "no" in r else f"{r.get('side')} {r.get('order')}")): r for r in J}
short = lambda v: (s if len(s := json.dumps(v, ensure_ascii=False)) < 70 else s[:67] + "...")
for f in LISTS:
    old = None; print(f"\n== {f}")
    for name, files in V:
        if f not in files or old and files[f] == old[1]: continue
        try: P = parts(f, files[f])
        except (ValueError, KeyError, TypeError, AttributeError) as e: print(f"{name}: can't be read ({e})"); continue
        if old is None: print(f"first version: {name}, {len(P)} entries"); old = P, files[f]; continue
        O = old[0]; L = [f"   + {k} {P[k].get('name', '')}" for k in P if k not in O] + [f"   - {k} {O[k].get('name', '')}" for k in O if k not in P]; count = {}
        for k in P:
            if k in O:
                for q in {**O[k], **P[k]}:
                    if O[k].get(q) != P[k].get(q) and q != "note": count[q] = count.get(q, 0) + 1; L.append(f"   {k} {q}: {short(O[k].get(q))} -> {short(P[k].get(q))}")
        if L: print(f"{old[2] if len(old) > 2 else 'first'} -> {name}: {len(L)} changes" + (" (" + ", ".join(f"{q} {c}" for q, c in sorted(count.items(), key=lambda x: -x[1])) + ")" if count else "")); print("\n".join(L))
        old = P, files[f], name
