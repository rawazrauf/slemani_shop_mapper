"""The address correction for Road 39: the same address on every shop we mapped (Rawaz's idea, 26 Dec 2026).
addr:street has to match the road's own name in OSM, which is Kurdish; the English form goes in addr:street:en (شەقام = Street, Rawaz, 26 Dec 2026).
39 is the road's number, not a house number. Prints the corrections as JSON; build_strip.py adds them to FIXES."""
import json, math
from shapely.geometry import Point, Polygon
ADDR = {"addr:street": "شەقامی جەمال عیرفان ٣٩", "addr:street:en": "39 Jamal Erfan Street", "addr:city": "سلێمانی", "addr:postcode": "46001"}   # 46001 is the whole city (Rawaz, local knowledge, 26 Dec 2026); the 46002 for Bakhtyari in web lists is not used
KINDS = ("shop", "amenity", "office", "craft", "healthcare", "leisure")
def fixes(side):
    E = json.load(open("data/osm_now.json")); N = {e["id"]: e for e in E if e["type"] == "node"}; k = 111320 * math.cos(math.radians(35.56))
    P = [Polygon([(N[n]["lon"] * k, N[n]["lat"] * 110950) for n in w["nodes"]]) for w in E if w["type"] == "way" and f"{side} side of Jamal Erfan" in (w.get("tags") or {}).get("note", "")]
    S = sorted((e for e in N.values() if e.get("user") == "Rawaz" and any(x in (e.get("tags") or {}) for x in KINDS) and any(p.contains(Point(e["lon"] * k, e["lat"] * 110950)) for p in P)), key=lambda e: e["lon"])
    street = [dict(t="node", id=e["id"], any=1, set={**ADDR, **({"addr:housenumber": None} if e["tags"].get("addr:housenumber") == "39" else {})}) for e in S]
    return [dict(name=f"Address and postcode on all {len(S)} shops", why=f"Street {ADDR['addr:street']}, as the road is called in OSM, 39 Jamal Erfan Street as its English form, city {ADDR['addr:city']} and postcode {ADDR['addr:postcode']}. The few older addresses are written the same way.", on=1, items=street),
            dict(name="English name on the road itself", why="Jamal Erfan has no name:en in OSM. With name:en=39 Jamal Erfan Street on both directions, the road's English name matches the English address.", on=0, items=[dict(t="way", road=1, id=i, any=1, set={"name:en": "39 Jamal Erfan Street"}) for i in (462555096, 1138708424)])]
if __name__ == "__main__":
    for f in fixes("north"): print(f["name"], len(f["items"]), f["why"])
