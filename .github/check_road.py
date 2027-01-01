"""Checks a pull request that brings a road. It only reads the files; nothing from the pull request is ever run.   python3 .github/check_road.py <base> <head>
Why so strict: the pages hold people's OSM logins, so a road may bring data and pictures but no code."""
import json, re, subprocess, sys
base, head = sys.argv[1:3]; git = lambda *a: subprocess.run(["git", *a], capture_output=True, check=True).stdout; bad = []; note = []
start = git("merge-base", base, head).decode().strip(); show = lambda c, p: git("show", f"{c}:{p}")
def strings(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for k, v in x.items(): yield k; yield from strings(v)
    elif isinstance(x, list):
        for v in x: yield from strings(v)
def pts(x):
    if isinstance(x, list) and len(x) >= 2 and isinstance(x[0], (int, float)) and isinstance(x[1], (int, float)): yield x[1], x[0]
    elif isinstance(x, list):
        for v in x: yield from pts(v)
def inside(lat, lon): return 35.45 < lat < 35.70 and 45.20 < lon < 45.60
def split(t): i = t.index("const ROADS = [") + 14; j = t.index("\n];") + 2; return t[:i] + t[j:], json.loads(t[i:j])
TOOLS = base.endswith("/tools"); secs = set()      # pull requests into tools: one section's data, never a script, because scripts run there with the Mapillary token
MADE = r"data/(s\d{3})/((read|buildings_read|outline|pins|shops_checked)\.json|outlines(_roofs)?\.geojson|((front|shops)_report|stuck|unclear)\.md|log\.jsonl|front_(left|right)_check\.jpg|front/(left|right)(\.json|_\d+\.webp))"
size = 0
for l in git("diff", "--name-status", "--no-renames", start, head).decode().splitlines():
    st, p = l.split("\t", 1)
    if TOOLS:
        m = re.fullmatch(MADE, p)
        if not m: bad.append(f"{p}: not something a preparer makes, so this needs a person to read every line"); continue
        secs.add(m[1])
        if st == "D": bad.append(f"{p}: removed"); continue
        b = show(head, p); size += len(b)
        if p.endswith(".webp") and not (b[:4] == b"RIFF" and b[8:12] == b"WEBP"): bad.append(f"{p}: not a real webp picture")
        if p.endswith(".jpg") and b[:3] != b"\xff\xd8\xff": bad.append(f"{p}: not a real jpg picture")
        if p.endswith((".json", ".geojson")):
            try: d = json.loads(b)
            except ValueError as e: bad.append(f"{p}: broken JSON ({e})"); continue
            x = [s for s in strings(d) if re.search(r"<\s*[a-zA-Z/!]|javascript:", s)]
            if x: bad.append(f"{p}: HTML in a text: {x[0][:60]!r}")
            if p.endswith("shops_checked.json"):
                S = d if isinstance(d, list) else []; note.append(f"{p}: {len(S)} shops, {sum(not s.get('name') for s in S)} without a name, {sum(not s.get('sure') for s in S)} not sure"); far = [s.get("id") for s in S if not inside(s.get("lat", 0), s.get("lon", 0))]
                if far: bad.append(f"{p}: outside Slemani: {far[:5]}")
        continue
    if p == "roads.js":
        try:
            (c0, r0), (c1, r1) = split(show(start, p).decode()), split(show(head, p).decode())
            if c0 != c1: bad.append("roads.js: only the list may change, not the code around it")
            if r1[:len(r0)] != r0: bad.append("roads.js: an existing road was changed; only add yours at the end")
            for r in r1[len(r0):]:
                if r.get("dir") != f"roads/{r.get('id')}/" or not re.fullmatch(r"[a-z0-9_]+", r.get("id", "")): bad.append(f"roads.js: \"dir\" must be roads/<id>/ for {r.get('id')}")
                if any("<" in s or "${" in s for s in strings(r)): bad.append("roads.js: no < or ${ in the texts")
        except Exception as e: bad.append(f"roads.js can't be read: {e}")
        continue
    ok = re.fullmatch(r"roads/[a-z0-9_]+/(south/)?(data|buildings|fix|play/play)\.json|roads/[a-z0-9_]+/(south/)?strip/\d+\.webp|roads/[a-z0-9_]+/(south/)?play/[\w-]+\.bin|roads/[a-z0-9_]+/(south/)?[\w-]+\.webp|photos/\d+\.webp|sections/s\d{3}\.geojson|sections/s\d{3}/(left|right)(\.json|_\d{1,2}\.webp)", p)
    if not ok: bad.append(f"{p}: not a road's data or picture, so this needs a person to read every line"); continue
    if p.startswith(("photos/", "sections/")) and st != "A": bad.append(f"{p}: existing {p.split('/')[0]} can't be changed or removed"); continue
    if st == "D": continue
    b = show(head, p); size += len(b)
    if p.endswith(".webp") and not (b[:4] == b"RIFF" and b[8:12] == b"WEBP"): bad.append(f"{p}: not a real webp picture")
    if p.endswith((".json", ".geojson")):
        try: d = json.loads(b)
        except ValueError as e: bad.append(f"{p}: broken JSON ({e})"); continue
        x = [s for s in strings(d) if re.search(r"<\s*[a-zA-Z/!]|javascript:", s)]
        if x: bad.append(f"{p}: HTML in a text: {x[0][:60]!r}")
        if p.endswith("/data.json"):
            S = d.get("shops", []); far = [s.get("id") for s in S if not inside(s["ll"][0], s["ll"][1])]; note.append(f"{p}: {len(S)} shops, {sum(not (s.get('name') or s.get('kn')) for s in S)} without a name, {sum(not s.get('tags') for s in S)} without a type")
            if far: bad.append(f"{p}: outside Slemani: {far[:5]}")
        elif p.endswith(".geojson"):
            F = d.get("features", []) if isinstance(d, dict) else []
            far = [f.get("properties", {}).get("id") for f in F if any(not inside(la, lo) for la, lo in pts((f.get("geometry") or {}).get("coordinates")))]; note.append(f"{p}: {len(F)} buildings")
            if far: bad.append(f"{p}: outside Slemani: {far[:5]}")
        elif p.startswith("sections/") and p.endswith(".json"):
            L = d.get("line", []) if isinstance(d, dict) else []
            if any(not inside(la, lo) for la, lo in pts(L)): bad.append(f"{p}: outside Slemani")
if len(secs) > 1: bad.append("more than one section: " + ", ".join(sorted(secs)))
if size > 200e6: bad.append(f"{size / 1e6:.0f} MB is too much for one road")
print(f"{size / 1e6:.1f} MB of road files"); print("\n".join(note)); print("\n".join("PROBLEM  " + x for x in bad[:40]) or "All fine. A person still has to look at the road itself."); sys.exit(bool(bad))
