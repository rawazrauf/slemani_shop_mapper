"""Names and numbers for Tawar (45) and Salahaddin Ayyubi (43), offered as a button on the buildings page (fix.json). Rawaz confirmed both on 25 Dec 2026.
Read from the blue street signs on the pole at their corner (Mapillary 1039458215646912 and 1037642422138632). Same form as Jamal Erfan has in OSM."""
import json
D = json.load(open("data/street_tags.json")); W = {r["id"]: r for r in D["roads"]}
S = [("شەقامی تەوار ٤٥", "45", {224095984: "Tawar, north part", 224100133: "Tawar, south part"}), ("شەقامی سەلاحەدینی ئەیوبی ٤٣", "43", {224096009: "Salahaddin Ayyubi, west of Tawar", 224096010: "Salahaddin Ayyubi, east of Tawar"})]
ways, say = {}, []
for name, ref, L in S:
    for i, t in L.items(): ways[i] = {"set": {"name": name, "name:ckb": name, "ref": ref}}; say.append([t, f"name={name}, name:ckb={name}, ref={ref}"])
json.dump({"id": "names-1", "lead": "Two streets by Jamal Erfan can get their names in OSM: Tawar (45) and Salahaddin Ayyubi (43).", "button": "Add the two street names", "title": "Tawar and Salahaddin Ayyubi",
           "text": "It only changes the name and number tags of these streets, as on the blue street signs. Their lines and other tags stay as they are now in OSM.", "list": say, "imagery": False,
           "comment": "Slemani: names and numbers of Tawar (45) and Salahaddin Ayyubi (43) streets, from the street signs",
           "v": {"way": {i: W[i]["version"] for i in ways}, "node": {}}, "nodes": {}, "ways": ways, "gone": {"way": [], "node": []}}, open("shop_mapper/fix.json", "w"), ensure_ascii=False, indent=0)
print({i: W[i]["version"] for i in ways})
j = W[462555096]["tags"]["name"]; ok = set(j) | set("توسحدنئبب٤٥٤٣")
print([hex(ord(c)) for c in sorted({c for n, _, _ in S for c in n} - set(j))])
