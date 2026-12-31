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
    # two phone numbers: the card shows both, and there's no tick and no upload before the mapper has chosen
    P2 = [X, NODE(77, KU["lat"], KU["lon"], name="Shkar", shop="yes", phone="0750 999 9999")]; OURS, THEIRS = "+964 770 123 4567", "+964 750 999 9999"; T2 = [dict(O, phone=OURS), dict(KU, id="s198_L70", lat=KU["lat"] + .0006, lon=KU["lon"] + 1e-6, **{"name": "Two", "name:ckb": "", "name:en": "Two"})]
    page(P2, T2); g.evaluate("go(0)"); t = g.inner_text("#phones"); ok("both phone numbers are on the card", OURS in t and THEIRS in t and "Which one" in t, t); g.click("#bOk"); ok("no tick before one is chosen", g.evaluate("[i, state(S[0])]") == [0, ""] and "phone number" in g.inner_text("#toast"))
    said = upload(); ok("ticked before OSM was read: held back", len(up) == 1 and 'id="77"' not in up[0] and "another phone number" in said, said[:300])
    for n, want in enumerate((OURS, THEIRS, THEIRS + ";" + OURS)):
        page(P2, T2); g.evaluate("go(0)"); g.click(f'#phones [data-w="{n}"]'); g.wait_for_timeout(50); shown = "phone=" + want in g.inner_text("#pre") and g.input_value("[data-k=phone]") == want and g.locator("#phones .on").count() == 1
        g.click("#bOk"); on = g.evaluate("[i, state(S[0])]") == [1, "q"]; said = upload(); ok(f"phone choice {n}: shown, ticked, uploaded", shown and on and f'k="phone" v="{want}"' in up[0] and "phone=" + want in said, (shown, on, re.findall('k="phone" v="[^"]*"', up[0])))
    page(P2, T2); g.evaluate("go(0)"); g.fill("[data-k=phone]", "0770 555 5555"); g.click("#bOk"); upload(); ok("or the mapper types another", "+964 770 555 5555" in up[0])
    page(P2, [dict(O, phone=OURS + ";" + THEIRS)]); no = g.locator("#phones").count(); upload(); ok("ours has OSM's number and one more: no question, both go up", no == 0 and f'v="{OURS};{THEIRS}"' in up[0])
    page([X, NODE(77, KU["lat"], KU["lon"], name="Shkar", shop="yes", phone=OURS + ";" + THEIRS)], [dict(O, phone=OURS)]); no = g.locator("#phones").count(); upload(); ok("OSM has ours and one more: no question, both stay", no == 0 and f'v="{OURS};{THEIRS}"' in up[0])
    page(P2, [dict(T2[0], signs=["none"])]); g.wait_for_selector("#phones .prow button:has-text('See the photo')"); ok("the sign's picture doesn't load: a way to the photo instead", g.locator("#sign img").count() == 0)
    c.route(re.compile(r".*/signs/one\.webp"), lambda r: r.fulfill(body='<svg xmlns="http://www.w3.org/2000/svg" width="90" height="40"/>', content_type="image/svg+xml")); page(P2, [dict(T2[0], signs=["one"])]); g.wait_for_timeout(300); ok("the sign is shown beside the numbers", g.evaluate("$('sign').querySelector('img').naturalWidth") == 90)
    # a held shop is answered with a button, not by ticking it again
    TW = [X, NODE(7, la, lo, name=KU["name"], shop="yes")]
    page(TW, [dict(KU), T2[1]]); upload(); g.evaluate("go(0)"); up.clear(); g.click("#bOk"); ok("a held shop isn't ticked without an answer", g.evaluate("[i, state(S[0])]") == [0, ""] and "same shop" in g.inner_text("#toast")); g.click("#other"); ok("another shop: ticked with that one tap", g.evaluate("state(S[0])") == "q"); g.click("#bUp"); g.wait_for_selector("#dok"); g.click("#dok"); g.wait_for_function("!uploading"); ok("and it goes up", len(up) == 1 and KU["name"] in up[0])
    page(TW, [dict(KU), T2[1]]); upload(); g.evaluate("go(0)"); g.click("#same"); ok("same shop: ours is left out", g.evaluate("state(S[0])") == "no"); g.evaluate("go(0)"); g.click("#bNo"); up.clear(); upload(); ok("put back again, it's asked again", not any(KU["name"] in u for u in up) and "Is it the same shop" in held()[0], held())
    page([X], [dict(O)], [NODE(77, KU["lat"] + .01, KU["lon"], name=KU["name"], shop="yes")]); upload(); g.evaluate("$('dlg').open && $('dlg').close(); go(0)"); g.click("#again"); ok("moved point, same shop: ticked with one tap", g.evaluate("state(S[0])") == "q"); g.click("#bUp"); g.wait_for_selector("#dok"); g.click("#dok"); g.wait_for_function("!uploading"); ok("and updated where it is now", '<modify><node id="77"' in up[0] and f'lat="{KU["lat"] + .01}"' in up[0])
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
