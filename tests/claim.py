"""The claim map (claim.html on main) with pretended GitHub issues: python3 tests/claim.py. Nothing reaches GitHub or OSM.
Needs Leaflet 1.9.4 in /tmp/leaf/package (npm pack leaflet@1.9.4)."""
import http.server, json, os, threading
from functools import partial
from playwright.sync_api import sync_playwright

SITE = os.path.abspath("shop_mapper")
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Q, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_port}/claim.html"

D = json.load(open(f"{SITE}/sections.json"))["sections"]
ready_free = [s["id"] for s in D if s["e"] == "ready" and not s.get("state")]
usable_free = next(s["id"] for s in D if s["e"] == "usable" and not s.get("state"))
film_free = next(s["id"] for s in D if s["e"] == "film" and not s.get("state"))

def iss(n, sid, state="open", reason=None, lb=()):
    return {
        "title": f"Section {sid}: test",
        "state": state,
        "state_reason": reason,
        "labels": [{"name": x} for x in ("claim", *lb)],
        "user": {"login": f"helper{n}"},
        "html_url": f"https://github.com/rawazrauf/slemani_shop_mapper/issues/{n}",
    }

# free (not_planned), prepared without geojson, prepared WITH geojson (198), finished without geojson, XSS title
ISS = [
    iss(1, ready_free[0], "closed", "not_planned"),
    iss(2, ready_free[1], "open", None, ["approved", "prepared"]),
    iss(3, "198", "open", None, ["approved", "prepared"]),
    iss(4, ready_free[2], "closed", "completed"),
    {**iss(5, "999"), "title": "<img src=x onerror=alert(1)>"},
]
ISS_DONE_198 = [iss(6, "198", "closed", "completed")]

bad = []
ok = lambda n, c, d="": (print("ok  " if c else "FAIL", n, d), bad.append(n) if not c else None)

def open_claim(b, issues, url=BASE, vp=(1180, 820)):
    c = b.new_context(viewport={"width": vp[0], "height": vp[1]}, has_touch=True)
    def route(r):
        u = r.request.url; h = u.split("/")[2]
        if h.startswith("127.0.0.1"): return r.continue_()
        if "leaflet@1.9.4" in u: return r.fulfill(path="/tmp/leaf/package/dist/" + u.split("/dist/")[1])
        if h == "api.github.com":
            return r.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps(issues))
        return r.abort()
    c.route("**/*", route)
    g = c.new_page(); g.errs = []; g.on("pageerror", lambda e: g.errs.append(str(e)))
    g.goto(url); g.wait_for_function("S.length>0"); g.wait_for_timeout(300)
    return g

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome") or None, args=["--no-sandbox"])
    g = open_claim(b, ISS)

    # Free ready section: preparing is open (30 Dec 2026)
    g.evaluate(f"pick(by.get('{ready_free[0]}'))"); g.wait_for_timeout(150)
    txt = g.inner_text("#card")
    ok("free ready section: Prepare it is open, no note",
       "Preparing opens when" not in txt
       and g.locator("#card .go button[disabled]").count() == 0
       and g.locator('#card .go a[href*="template=prepare.yml"]').count() == 1)

    # Free usable (amber) section invites street photographers
    g.evaluate(f"pick(by.get('{usable_free}'))"); g.wait_for_timeout(150)
    links = [a.get_attribute("href") for a in g.locator("#card a").all()]
    ok("amber section invites street photographers",
       any(h and h.endswith("CONTRIBUTING.md#1-street-photographers") for h in links))

    # Red (film) section invites street photographers
    g.evaluate(f"pick(by.get('{film_free}'))"); g.wait_for_timeout(150)
    links = [a.get_attribute("href") for a in g.locator("#card a").all()]
    ok("red section invites street photographers",
       any(h and h.endswith("CONTRIBUTING.md#1-street-photographers") for h in links))

    # Prepared ("To map") section without geojson: Map it enabled, no Galawezh shut note, no section.html link
    g.evaluate(f"pick(by.get('{ready_free[1]}'))"); g.wait_for_timeout(250)
    txt = g.inner_text("#card")
    links = [a.get_attribute("href") for a in g.locator("#card a").all()]
    ok("prepared section (no geojson): Map it open, no section link",
       "Map it" in txt
       and "Preparing opens when Galawezh" not in txt
       and any(h == "https://github.com/rawazrauf/slemani_shop_mapper/issues/2" for h in links)
       and not any(h and h.startswith("section.html?s=") for h in links))

    # Prepared ("To map") section WITH geojson (198): Map it AND section.html?s=s198 link
    g.evaluate("pick(by.get('198'))"); g.wait_for_timeout(300)
    links = [a.get_attribute("href") for a in g.locator("#card a").all()]
    ok("prepared section (with geojson): links to section.html?s=s198",
       "section.html?s=s198" in links
       and any(h == "https://github.com/rawazrauf/slemani_shop_mapper/issues/3" for h in links))

    # Finished section with a closed claim and a recorded mapper: both are named
    g2 = open_claim(b, [iss(7, "551", "closed", "completed")]); g2.evaluate("pick(by.get('551'))"); g2.wait_for_timeout(250)
    ok("finished claimed section: preparer and mapper named", "Prepared by @helper7, mapped by Rawaz." in g2.inner_text("#card"))

    # Finished section with no mapper recorded: Prepared by + Fotoshi, no section.html link
    g.evaluate(f"pick(by.get('{ready_free[2]}'))"); g.wait_for_timeout(250)
    txt = g.inner_text("#card")
    links = [a.get_attribute("href") for a in g.locator("#card a").all()]
    ok("finished section (no geojson): Fotoshi link, no section link",
       "Prepared by @helper4" in txt and "Mapped by" not in txt and "Fotoshi" in txt
       and not any(h and h.startswith("section.html?s=") for h in links))

    e1 = list(g.errs); g.context.close()

    # Finished ("Done") section WITH geojson (198): links to section.html?s=s198
    g = open_claim(b, ISS_DONE_198)
    g.evaluate("pick(by.get('198'))"); g.wait_for_timeout(300)
    links = [a.get_attribute("href") for a in g.locator("#card a").all()]
    ok("finished section (with geojson): links to section.html?s=s198", "section.html?s=s198" in links)
    e2 = list(g.errs); g.context.close()

    # ?preview=1 enables Prepare it on a free section, and phone layout has no overflow
    g = open_claim(b, ISS, url=f"{BASE}?preview=1&s={ready_free[0]}", vp=(390, 844))
    links = [a.get_attribute("href") for a in g.locator("#card .go a").all()]
    sw = g.evaluate("document.documentElement.scrollWidth")
    ok("preview=1 enables Prepare it and phone fits 390px",
       any(h and "template=prepare.yml" in h for h in links) and sw <= 390, f"scrollWidth={sw}")
    e3 = list(g.errs); g.context.close()
    ok("no errors on claim.html", not (e1 + e2 + e3), str((e1 + e2 + e3)[:2]))
    b.close()

print("RESULT:", f"{len(bad)} failed: {bad}" if bad else "all good")
raise SystemExit(bool(bad))
