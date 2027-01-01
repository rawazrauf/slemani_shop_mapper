"""python3 tests/left_out.py: "Leave out" shared between devices, on section 551 against a pretend OSM: the shared list, put back, the changeset's tags, the home page, sync_left_out.py.
Needs Leaflet 1.9.4 in /tmp/leaf/package (npm pack leaflet@1.9.4). Nothing reaches the real OSM."""
import functools, http.server, json, os, re, subprocess, sys, threading
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, ROOT)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT + "/shop_mapper")); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{srv.server_port}/"
LIST = {"s551": {"buildings": ["L14", "R5"], "shops": ["R09"]}}; cs = []; bad = []
def ok(n, c, d=""): print("ok  " if c else "FAIL", n, d); bad.append(n) if not c else None
def osm(r):
    q = r.request; u = q.url; h = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}
    if q.method == "OPTIONS": return r.fulfill(body="", headers=h)
    if re.search(r"/node/\d+\.json", u): return r.fulfill(status=410, headers=h)      # an older point outside the box: deleted
    if q.method == "GET": return r.fulfill(json={"elements": []}, headers=h)
    if u.endswith("changeset/create"): cs.append({t.get("k"): t.get("v") for t in ET.fromstring(q.post_data).iter("tag")}); return r.fulfill(body="77", headers=h)
    if u.endswith("/upload"): return r.fulfill(body="<diffResult>" + "".join(f'<{k} old_id="{i}" new_id="{900 - int(i)}" new_version="1"/>' for k, i in re.findall(r'<(node|way) id="(-\d+)"', q.post_data)) + "</diffResult>", headers=h)
    return r.fulfill(body="", headers=h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"]); errs = []
    def device(shared=LIST):
        c = b.new_context(viewport={"width": 1180, "height": 820})
        def route(r):
            u = r.request.url
            if "left_out.json" in u: return r.fulfill(json=shared) if shared is not None else r.fulfill(status=404, body="")
            if u.startswith(U): return r.continue_()
            if "api.openstreetmap.org" in u: return osm(r)
            if "leaflet@1.9.4" in u: return r.fulfill(path="/tmp/leaf/package/dist/" + u.split("/dist/")[1])
            return r.abort()
        c.route("**/*", route); c.add_init_script('try{localStorage.setItem("ssm_osm_token",JSON.stringify("pretend"))}catch(e){}'); g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e))); return g
    def go(g, what): g.goto(U + what); g.wait_for_timeout(1500)
    out = lambda g: g.evaluate("B.filter(b=>b.st==='no').map(b=>b.id).sort()")
    g = device(); go(g, "section.html?s=s551"); ok("a new device has the shared list", out(g) == ["L14", "R5"], out(g))
    g.evaluate("select(B.find(b=>b.id==='R5'))"); g.wait_for_timeout(400); ok("the button says so", g.inner_text("#no") == "Put it back"); g.click("#no"); g.reload(); g.wait_for_timeout(1500); ok("put back stays after a reload", out(g) == ["L14"], out(g))
    g.evaluate("select(B.find(b=>b.id==='R23'))"); g.wait_for_timeout(400); g.click("#no"); g.click("#undo"); ok("undo", out(g) == ["L14"]); g.evaluate("select(B.find(b=>b.id==='R23'))"); g.wait_for_timeout(300); g.click("#no")
    g.evaluate("(()=>{B.find(b=>b.id==='R30').st='q';save();draw()})()"); g.click("#bUp"); g.wait_for_selector("#dlg[open]"); g.click("[data-ok]"); g.wait_for_timeout(700)
    ok("the changeset has the whole list", bool(cs) and cs[-1].get("left_out:buildings") == "s551: L14 R23", cs[-1:] )
    go(g, "index.html"); t = g.inner_text("body"); ok("the home page counts it", bool(re.search(r"Section 551.*?2 left out", t, re.S)), re.findall(r".*buildings? .*|.*left out.*", t)[:8])
    g = device(); go(g, "shops.html?s=s551"); v = "S.filter(s=>state(s)==='no').map(s=>s.id)"; ok("shops: shared list", g.evaluate(v) == ["s551_R09"])
    g.evaluate("go(S.findIndex(s=>s.id==='s551_R09'))"); g.wait_for_timeout(300); ok("shops: button", g.inner_text("#bNo") == "Put back"); g.click("#bNo"); g.reload(); g.wait_for_timeout(1500); ok("shops: put back stays", g.evaluate(v) == [])
    g.evaluate("(()=>{set(S.find(s=>s.id==='s551_R13'),{v:'q',held:''});draw()})()"); g.click("#bUp"); g.wait_for_selector("#dlg[open]"); g.click("#dok"); g.wait_for_timeout(700); ok("shops: everything put back is said too", cs[-1].get("left_out:shops") == "s551: none", cs[-1:])
    for bad_list in (None, [], {"s551": "x"}, {"s551": {"buildings": "L14"}}):
        g = device(bad_list); go(g, "section.html?s=s551"); ok(f"shared list {bad_list}: page works", g.evaluate("B.length") == 30 and out(g) == [])
    L = g.evaluate("LEFT.tags('s551','buildings',Array.from({length:120},(_,i)=>'R'+(i+1)))"); ok("long lists are split", len(L) == 3 and all(len(x) <= 255 for x in L.values()) and " ".join(x[6:] for x in L.values()).split() == [f"R{i}" for i in range(1, 121)])
    import sync_left_out as Y
    R = Y.lists([{"id": 5, "user": "a", "tags": {"left_out:buildings": "s551: L14"}}, {"id": 9, "user": "b", "tags": {"left_out:buildings": "s551: R23", "left_out:buildings:2": "s551: R24 <x>"}}, {"id": 11, "user": "c", "tags": {"left_out:buildings": "s588: R1"}}]); ok("sync: newest list, known numbers only", R["buildings"][0]["id"] == 9 and R["buildings"][1] == ["R23", "R24"])
    ok("no errors on the pages", not errs, errs[:3])
print("FAILED" if bad else "all fine", bad); sys.exit(bool(bad))
