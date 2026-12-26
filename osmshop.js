// A shop as OSM has it: the colour of its dot, and a card with the real data, read from OSM when the dot is tapped. Used by the Shops and Buildings pages.
const OSMSHOP = (() => {
  const API = "https://api.openstreetmap.org/api/0.6/", esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const DONE = "#1fb35c", OLD = "#9aa3b2";
  const done = (t) => !!t.check_date;                                            // completed: mapped or checked by us, so it says when it was last seen
  const name = (t) => t["name:en"] || t.name || t["name:ckb"] || t["name:ar"] || "No name";
  const dot = (t, r) => ({ radius: r, color: "#fff", weight: 2, fillColor: done(t) ? DONE : OLD, fillOpacity: 1 });
  const day = (s) => new Date(s).toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
  const body = (t, m) => `<p class="osmst"><i style="background:${done(t) ? DONE : OLD}"></i>${done(t) ? `Completed. Last seen ${esc(t.check_date)}` : "In OSM, but not checked by us yet"}</p><table class="osmt">${Object.entries(t).sort(([a], [b]) => a.localeCompare(b)).map(([k, v]) => `<tr><th>${esc(k)}</th><td><bdi>${esc(v)}</bdi></td></tr>`).join("")}</table><p class="osmm">${m}</p>`;
  // e: {id, way?, tags} as the map knows it now. extra: buttons [label, action]
  async function open(e, d, extra = []) {
    const kind = e.way ? "way" : "node", id = e.way || e.id, t = e.tags, btn = extra.map(([l], i) => `<button class="b" data-e="${i}">${esc(l)}</button>`).join("");
    d.innerHTML = `<h2 tabindex="-1" autofocus style="outline:none"><bdi>${esc(name(t))}</bdi></h2><div class="osmb">${body(t, "Reading OSM…")}</div><p class="osml"><a target="_blank" rel="noopener" href="https://www.openstreetmap.org/${kind}/${id}">See it on OSM</a><a target="_blank" rel="noopener" href="https://www.openstreetmap.org/edit?editor=id&${kind}=${id}">Edit in iD</a>${/^\d+$/.test(t.mapillary || "") ? `<a target="_blank" rel="noopener" href="https://www.mapillary.com/app/?pKey=${t.mapillary}&focus=photo">Photo</a>` : ""}</p><p class="row">${btn}<button class="b ok" data-x>Close</button></p>`;
    d.querySelector("[data-x]").onclick = () => d.close(); d.querySelectorAll("[data-e]").forEach((b) => (b.onclick = () => { d.close(); extra[+b.dataset.e][1](); })); if (!d.open) d.showModal(); d.scrollTop = 0; const box = d.querySelector(".osmb");
    try { const r = await fetch(`${API}${kind}/${id}.json`, { cache: "no-store" }); if (!box.isConnected) return; if (r.status === 410 || r.status === 404) { box.innerHTML = body(t, "It has been deleted in OSM since this page read it."); return; } if (!r.ok) throw 0; const o = (await r.json()).elements[0]; if (!box.isConnected) return;
      d.querySelector("h2 bdi").textContent = name(o.tags || {}); box.innerHTML = body(o.tags || {}, `${kind === "way" ? "Building outline" : "Point"} ${o.id}, version ${o.version}. Last changed by ${esc(o.user || "someone")}, ${day(o.timestamp)}.`); }
    catch (x) { if (box.isConnected) box.querySelector(".osmm").textContent = "Couldn't reach OSM just now. This is what the page read earlier."; } }
  const css = document.createElement("style"); css.textContent = ".osmst{display:flex;gap:8px;align-items:center;margin:0 0 10px}.osmst i{width:14px;height:14px;border-radius:50%;border:2px solid #fff;flex:none}.osmt{width:100%;border-collapse:collapse;font-size:14px}.osmt th,.osmt td{text-align:left;vertical-align:top;padding:6px 8px 6px 0;border-top:1px solid #363b46;font-weight:400;overflow-wrap:anywhere}.osmt th{color:#a3a9b5;width:38%}.osmm{color:#a3a9b5;font-size:14px;margin:8px 0}.osml{display:flex;flex-wrap:wrap;gap:6px 18px;margin:0 0 12px}.osml a{color:#8ab4ff;padding:6px 0}"; document.head.append(css);
  return { open, done, dot, name, DONE, OLD };
})();
