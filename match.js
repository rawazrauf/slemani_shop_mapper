// Is a prepared shop the same place as one that OSM has? One rule for the home page, the buildings page and the shops page. Tests: tests/shops_guard.py on the branch tools.
// Points are {id, lat, lon, tags}; a prepared shop is a line of shops.json together with the mapper's changes.
const MATCH = (() => {
  const MAIN = ["shop", "amenity", "office", "tourism", "leisure", "healthcare", "craft"], NAMES = ["name", "name:en", "name:ckb", "name:ar"];
  const digits = (x) => x.replace(/[٠-٩]/g, (c) => c.charCodeAt(0) - 0x660).replace(/[۰-۹]/g, (c) => c.charCodeAt(0) - 0x6f0);
  const swap = (x, m) => x.replace(/./gu, (c) => m[c] || c);
  // The same word typed on an Arabic or a Kurdish keyboard. Marks go only from Latin letters, or ئ would become ی
  const norm = (x) => digits(swap(String(x || "").toLowerCase().replace(/[هھ][\u200c\u0654]/g, "ە").normalize("NFKD").replace(/[\u0300-\u036f\u0640]/g, "").normalize("NFKC"), { "ي": "ی", "ى": "ی", "ك": "ک", "ة": "ە", "ۀ": "ە", "ھ": "ه" })).replace(/[^\p{L}\p{N}]+/gu, "");
  // An Arabic keyboard has no ێ ۆ ڕ ڵ ە. Good enough to ask the mapper, never to decide
  const loose = (x) => swap(norm(x), { "ێ": "ی", "ۆ": "و", "ڕ": "ر", "ڵ": "ل", "ە": "ه", "أ": "ا", "إ": "ا", "آ": "ا" });
  const names = (t, f = norm) => NAMES.map((k) => f(t[k])).filter(Boolean);
  const same = (a, b) => names(a).some((x) => names(b).includes(x));
  const alike = (a, b, f = norm) => names(a, f).some((x) => names(b, f).some((y) => x === y || (Math.min(x.length, y.length) >= 4 && (x.includes(y) || y.includes(x)))));
  const like = (a, b) => alike(a, b, loose);
  const away = (a, b) => Math.hypot((a.lat - b.lat) * 111195, (a.lon - b.lon) * 90400);
  const kind = (d, t) => MAIN.some((k) => t[k] && new RegExp(`(^|;\\s*)${k}=${t[k].replace(/[^\w]/g, "\\$&")}\\s*(;|$)`).test(d.tag || ""));
  // d is e: the same number, the same photo and name, or the same name right there. One name inside the other only if both are the same kind of place
  const isIn = (e, d) => e.id === d.node || (!!d.mapillary && e.tags.mapillary === d.mapillary && !!norm(d.name) && norm(e.tags.name) === norm(d.name)) || (away(e, d) < 15 && (same(e.tags, d) || (alike(e.tags, d) && kind(d, e.tags))));
  // metres from a point to an outline [[lat, lon], ...]; 0 inside
  function toRing(p, ring) {
    const q = ring.map(([la, lo]) => [(lo - p.lon) * 90400, (la - p.lat) * 111195]); let best = Infinity, inside = false;
    for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
      const [ax, ay] = q[j], [bx, by] = q[i], dx = bx - ax, dy = by - ay, n = dx * dx + dy * dy, t = n ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / n)) : 0;
      best = Math.min(best, Math.hypot(ax + t * dx, ay + t * dy)); if (ay > 0 !== by > 0 && 0 < ax + (dx * -ay) / dy) inside = !inside;
    }
    return inside ? 0 : best;
  }
  return { MAIN, digits, norm, names, alike, like, away, isIn, toRing };
})();
