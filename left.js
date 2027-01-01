// What mappers chose to leave out, for every device: sections/left_out.json, { "s551": { "buildings": ["L14"], "shops": ["R09"] } }.
// An upload writes the mapper's whole list into its changeset (left_out:buildings, left_out:shops); sync_left_out.py on the branch tools brings it into the file.
// The file is only the starting point: what was decided on this device counts more. Test: tests/left_out.py on tools.
const LEFT = (() => {
  let A = {};
  const short = (id) => String(id).replace(/^s\d{3}_/, "");
  const list = (sid, kind) => { const L = Object.hasOwn(A, sid) && A[sid] && A[sid][kind]; return Array.isArray(L) ? L : []; };
  const load = async () => { try { const r = await fetch("sections/left_out.json", { cache: "no-cache" }); const x = r.ok ? await r.json() : null; if (x && typeof x === "object") A = x; } catch (e) { /* without the list nothing counts as left out */ } };
  const has = (sid, kind, id) => list(sid, kind).includes(short(id));
  // The changeset's tags. OSM allows 255 characters for a value, so a long list goes on in left_out:buildings:2. "none": everything was put back
  const tags = (sid, kind, ids) => {
    if (!ids.length && !list(sid, kind).length) return {};
    const out = {}, parts = [[]];
    for (const id of ids.map(short)) { if ((parts.at(-1).join(" ") + " " + id).length > 240) parts.push([]); parts.at(-1).push(id); }
    parts.forEach((p, n) => (out[`left_out:${kind}${n ? ":" + (n + 1) : ""}`] = `${sid}: ${p.join(" ") || "none"}`));
    return out;
  };
  return { load, has, tags };
})();
