"""python3 tests/shops_guard.py: What the shops page holds back or keeps when OSM already knows a place: other spellings of a name, shops on a building outline, older points that moved, tags that must not get lost.
Every case is section 198's page with a few invented places in a fake OSM; nothing reaches the real one. Needs Leaflet 1.9.4 in /tmp/leaf/package (npm pack leaflet@1.9.4)."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(["python3", "-m", "http.server", "8771", "-d", ROOT + "/shop_mapper"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
els, far, up, errs, bad = [], [], [], [], []      # els: what map.json answers; far: nodes outside its box, found only by their number
def ok(name, cond, note=""):
    print("ok  " if cond else "FAIL", name, note); cond or bad.append(name)
def osm(r):
    u, m = r.request.url, r.request.method; H = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}
    if "map.json" in u: return r.fulfill(json={"elements": els}, headers=H)
    if "ways.json" in u: return r.fulfill(json={"elements": []}, headers=H)
    if q := re.search(r"/node/(\d+)\.json", u):
        e = next((e for e in els + far if e["type"] == "node" and e["id"] == int(q[1])), None)
        return r.fulfill(json={"elements": [e]}, headers=H) if e else r.fulfill(status=410, body="", headers=H)
    if m == "POST" and "/upload" in u:
        b = r.request.post_data; up.append(b)
        return r.fulfill(body="<diffResult>" + "".join(f'<node old_id="{i}" new_id="{10**10 - int(i)}" new_version="1"/>' for i in re.findall(r'<node id="(-\d+)"', b)) + "</diffResult>", headers=H)
    return r.fulfill(body="999" if "create" in u else "", headers=H)
NODE = lambda i, lat, lon, **t: dict(type="node", id=i, version=3, lat=lat, lon=lon, tags={k.replace("__", ":"): v for k, v in t.items()})
S = json.load(open(ROOT + "/shop_mapper/sections/s198/shops.json")); KU = next(s for s in S if s["name"] == s["name:ckb"] and re.search("[یک]", s["name"]) and len(s["name"]) > 6 and not s["existing_node"])
ARABIC = lambda x: x.translate(str.maketrans("یک", "يك")); LOOSE = lambda x: ARABIC(x.translate(str.maketrans("ێۆڕڵە", "یورله"))); near = lambda s, m=6: (s["lat"] + m / 111195, s["lon"])
SHOPS = [dict(KU)]
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 390, "height": 844})
    c.route(re.compile(r"https://api\.openstreetmap\.org/.*"), osm); c.route(re.compile(r".*/s198/shops\.json"), lambda r: r.fulfill(json=SHOPS)); c.route(re.compile(r".*leaflet\.(js|css)$"), lambda r: r.fulfill(path="/tmp/leaf/package/dist/" + r.request.url.split("/")[-1]))
    c.route(re.compile(r".*(mapillary|virtualearth)\.(com|net)/.*"), lambda r: r.abort())
    g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e)))
    def page(elements, shops=None, outside=()):
        """The page as a mapper finds it who has ticked every shop; then one upload."""
        SHOPS[:] = shops or [dict(KU)]; els[:] = elements; far[:] = outside; up.clear(); g.goto("http://localhost:8771/shops.html?s=s198"); g.evaluate("localStorage.clear(); localStorage.setItem('ssm_osm_token', '\"fake\"')"); g.reload(); g.wait_for_function("osm.nodes.length > 0 || document.getElementById('toast').textContent.includes('read OSM')")
    def upload():
        g.evaluate("S.forEach(s => set(s, {v: 'q'})); draw()"); g.click("#bUp"); g.wait_for_selector("#dlg[open]"); said = g.inner_text("#dlg")
        if g.is_visible("#dok"): g.click("#dok"); g.wait_for_function("!uploading")
        else: g.click("#dx")
        return said
    held = lambda: g.evaluate("S.map(s => cur(s).held || '')"); la, lo = near(KU); X = NODE(1, KU["lat"], KU["lon"] + .0004, highway="crossing")
    # the same place under another spelling
    page([X, NODE(7, la, lo, name=ARABIC(KU["name"]), shop="yes")]); said = upload(); ok("Arabic keyboard: ي ك for ی ک is the same name", not up and "Nothing to upload" in said, held())
    ok("the dialog names it, a tap opens it", KU["name"] in g.evaluate("$('dlg').textContent")); g.evaluate("$('dlg').querySelector('[data-n]').click()"); ok("its card says why", "OSM already has" in g.inner_text("#info"))
    upload(); ok("ticked again, it goes up", len(up) == 1)
    page([X, NODE(7, la, lo, name=KU["name"], shop="yes")]); upload(); els.append(NODE(8, *near(KU, 20), name=KU["name"], shop="yes")); upload(); ok("allowing one place doesn't allow the next", not up and "point 8" in held()[0], held())
    page([X, NODE(7, la, lo, name=LOOSE(KU["name"]), shop="yes")]); upload(); ok("a keyboard without ێ ۆ ڕ ڵ: the mapper is asked", not up and held()[0] != "", held())
    page([X, NODE(7, la, lo, name=KU["name"] + "ستان", shop="yes" if "shop=yes" not in KU["tag"] else "books", check_date="2026-12-01")]); ok("a longer name of another kind isn't taken for this shop", g.evaluate("state(S[0])") != "up"); upload(); ok("but the mapper is asked", not up and held()[0] != "")
    page([X, NODE(7, la, lo, name="Another shop", shop="yes")]); upload(); ok("another name isn't held back", len(up) == 1)
    # a shop that OSM has on the outline of its building
    q = [NODE(20 + k, KU["lat"] + a, KU["lon"] + o) for k, (a, o) in enumerate([(-.0001, -.0001), (-.0001, .0001), (.0001, .0001), (.0001, -.0001)])]
    page([X, *q, dict(type="way", id=9, version=1, nodes=[20, 21, 22, 23, 20], tags={"building": "yes", "shop": "yes", "name": KU["name"]})]); said = upload(); ok("a shop on a building outline is held back", not up and "Nothing to upload" in said, held())
    q = [NODE(20 + k, KU["lat"] + a, KU["lon"] + o) for k, (a, o) in enumerate([(.00005, -.0009), (.00005, .0009), (.0003, .0009), (.0003, -.0009)])]
    page([X, *q, dict(type="way", id=9, version=1, nodes=[20, 21, 22, 23, 20], tags={"building": "yes", "shop": "yes", "name": KU["name"]})]); upload(); ok("also from the middle of a long wall", not up and "outline 9" in held()[0], held())
    # an older point that is no longer where it was
    O = dict(KU, existing_node=77)
    page([X], [O], [NODE(77, KU["lat"] + .01, KU["lon"], name=KU["name"], shop="yes")]); g.evaluate("set(S[0], {moved: 1})"); upload(); ok("an older point that was moved away isn't doubled", not up, held()); upload(); x = up[0] if up else ""; ok("ticked again: updated where it is now, though the pin was dragged before", '<modify><node id="77"' in x and f'lat="{KU["lat"] + .01}"' in x, x[:160])
    page([X], [O], [NODE(77, KU["lat"] + .01, KU["lon"], name="Shkar", shop="yes")]); upload(); g.evaluate("$('dlg').open && $('dlg').close(); go(0)"); g.click("#apart"); upload(); ok("said to be another shop: a new point, the older one untouched", len(up) == 1 and "<create><node" in up[0] and 'id="77"' not in up[0])
    page([X], [O], [dict(NODE(77, 0, 0), visible=False)]); upload(); ok("a deleted older point: a new one is made", len(up) == 1 and "<create><node" in up[0])
    # what an update may not lose
    page([X, NODE(77, KU["lat"], KU["lon"], name="مطعم قديم", alt_name="Old name", shop="yes", phone="+964 770 000 0000", check_date="2099-01-01")], [dict(O, **{"name": "Shkar", "name:ckb": "", "name:en": "Shkar", "phone": ""})]); upload(); x = up[0] if up else ""
    ok("alt_name keeps what was there", "Old name" in x and "مطعم قديم" in x, re.findall('k="alt_name" v="[^"]*"', x)); ok("a newer date in OSM stays", "2099-01-01" in x); ok("its phone stays", "+964 770 000 0000" in x)
    page([X, NODE(77, KU["lat"], KU["lon"], name="Shkar", shop="yes", phone="0750 999 9999")], [dict(O, phone="0770 123 4567")]); said = upload(); ok("the dialog shows what will be there", "0750 999 9999" in said and "0770 123 4567" not in said); ok("another phone number in OSM stays", "0750 999 9999" in up[0]); g.evaluate("localStorage.clear(); localStorage.setItem('ssm_osm_token', '\"fake\"')"); g.reload(); g.wait_for_function("osm.nodes.length > 0"); g.fill("[data-k=phone]", "0770 123 4567"); up.clear(); upload(); ok("unless the mapper typed ours", "+964 770 123 4567" in up[0])
    # two shops nobody could read, on one photo
    N = [dict(KU, id=f"s198_L9{k}", **{"name": "", "name:ckb": "", "name:en": "", "name:ar": ""}, lat=KU["lat"] + k * .0003) for k in (1, 2)]
    page([X, NODE(88, N[0]["lat"], N[0]["lon"], shop="yes", mapillary=KU["mapillary"], check_date="2026-12-01")], N); ok("two shops without a name on one photo: neither vanishes", g.evaluate("S.map(s => state(s))") == ["", ""]); upload(); h = held(); ok("the one on the same spot is asked about, the other goes up", len(up) == 1 and up[0].count("<node") == 1 and "no name" in h[0] and not h[1], h)
    # the next card after a tick
    T = [dict(KU, id=f"s198_L8{k}", lat=KU["lat"] + k * .0003, lon=KU["lon"] + k * 1e-6, **{"name": n, "name:ckb": "", "name:en": n}) for k, n in enumerate(("One", "Two", "Three"))]
    page([X], T); g.evaluate("go(1)"); g.click("#bOk"); a = g.evaluate("i"); g.click("#bOk"); z = g.evaluate("i"); g.click("#bOk"); ok("a tick goes to the next shop still to check, and says when all are", (a, z) == (2, 0) and "All checked" in g.inner_text("#toast"), (a, z))
    # phone numbers as people write them
    page([X]); W = {"0770 123 4567": "+964 770 123 4567", "٠٧٧٠ ١٢٣ ٤٥٦٧": "+964 770 123 4567", "۰۷۷۰۱۲۳۴۵۶۷": "+964 770 123 4567", "00964 770 123 4567": "+964 770 123 4567", "+9647701234567": "+964 770 123 4567", "0770 123 4567, 0750 123 4567": "+964 770 123 4567;+964 750 123 4567", "0770 123 4567 / 0750 123 4567": "+964 770 123 4567;+964 750 123 4567", "+964 770 123 4567;+964 750 124 4448": "+964 770 123 4567;+964 750 124 4448", "0770 123 4567/8": "0770 123 4567/8", "+964 (0)770 123 4567": "+964 770 123 4567", "0770 123 4567 (Ahmad)": "0770 123 4567 (Ahmad)", "053 328 8335": "+964 53 328 8335", "0770 123 4567,": "+964 770 123 4567", "\u200e0770–123–4567": "+964 770 123 4567", "6666": "6666"}
    for a, z in W.items(): v = g.evaluate("x => phone(x)", a); ok(f"phone {a}", v == z, v)
print("errors", errs); srv.kill(); errs and bad.append("errors"); print("RESULT:", f"{len(bad)} failed: {bad}" if bad else "all good"); sys.exit(bool(bad))
