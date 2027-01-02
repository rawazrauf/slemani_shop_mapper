# Section 421 — Shop Front Check Report

Checked all 20 street-front sheets (`left_01`–`left_10` and `right_01`–`right_10`) against the drafted shop list (`data/s421/shops_checked.json`) and existing OSM nodes (`data/s421/osm_now.json`).

## Left side
- `left_01`: Checked (10–50 m). Haji Jamal Mosque (`s421_L01`) and adjacent residential/wall frontage; no missed shops.
- `left_02`: Checked (70–110 m). Confirmed `s421_L02` (`کۆمپانیای سەگرمە`) still present in 2026-11-06 photo; matched `s421_L03` (`Castello`) to OSM node `4188983989` and `s421_L07` (`چێشتخانە و کەبابی سەهۆڵەکە`) to `9137916317`. No missed shops.
- `left_03`: Checked (130–170 m). Fixed `s421_L09` (`SMOKE`) tag from invalid `shop=e-cigarette` to `shop=tobacco`; matched `s421_L17` (`کافێ سولی گراند`) to OSM node `8859787017`. No missed shops.
- `left_04`: Checked (190–230 m). All Suli Grand / Saholaka ground- and upper-floor shops accounted for; no missed shops.
- `left_05`: Checked (250–290 m). Added two missed shops seen in the 2026-07-29 photo at 250 m: `s421_L55` (`مارکێتی میناسا`, `shop=convenience`) and `s421_L56` (`بەغدادی`, `amenity=fast_food`). Confirmed `s421_L33` (`ساردەمەنی لالۆ`) in 2026-08-18 photo and matched `s421_L28` (`لالۆ`) to OSM node `8477103902`.
- `left_06`: Checked (310–350 m). Added way-conflict questions for `s421_L34`–`s421_L36` regarding misnamed OSM way `777726644`. No missed shops.
- `left_07`: Checked (370–410 m). Confirmed `s421_L40` (`MIHRAKO`, ground-level entrance set to `level=0`) and `s421_L41` (`MIHRAKO FastFood`) in 2026-08-18 photo. No missed shops.
- `left_08`: Checked (430–470 m). Confirmed `s421_L49` (`HAYATI`) in 2026-08-18 photo and matched `s421_L50` (`کافتریای ماڵی ئاغا`) to OSM node `10243700912`. No missed shops.
- `left_09`: Checked (490–530 m). Confirmed `s421_L51` (`SAN COFFEE`) in 2026-07-29 photo and matched to OSM node `6163644285`. No missed shops.
- `left_10`: Checked (550–590 m). Matched `s421_L53` (`SULAIMANY CHAMBER OF COMMERCE & INDUSTRY`) to OSM node `4609881389`. No missed shops.

## Right side
- `right_01`: Checked (10–50 m). Confirmed `s421_R02` (`بانکی موسل` / `مصرف الموصل`, fixed Kurdish/Arabic script tags), `s421_R03` (`عقارات الملك الذهبي`), and `s421_R04` (`ROYAL DESIGN`) in 2026-11-06 photo. No missed shops.
- `right_02`: Checked (70–110 m). Confirmed `s421_R05` (`ئاسیا فۆن`), `s421_R10` (unnamed `shop=alcohol`), `s421_R12` (`کۆمپانیای سروشتی جوان بۆ ئاڵوگۆڕی دراو`), and `s421_R13` (`صيدلية سالم`) in 2026-08-18 photos. Removed `s421_R08` (`DINAM Advertising`), whose upper-floor sign is covered by silver metal cladding in 2026-08-18. No missed shops.
- `right_03`: Checked (130–170 m). Added Salim Mall way `893395151` note to `s421_R14`–`s421_R16`. No missed shops.
- `right_04`: Checked (190–230 m). Confirmed `s421_R17` (`القيصر`), `s421_R18` (`POILO`), `s421_R19` (`MUNCHEN SPORT`), and `s421_R20` (`HERMOSE`) in 2026-08-18 photos; added Salim Mall way `893395151` note. No missed shops.
- `right_05`: Checked (250–290 m). Confirmed `s421_R21` (`TAZA`), `s421_R22` (`Fardo Travel`, matched to OSM node `4739585624`), `s421_R27` (`LEGEND`, updated to `leisure=amusement_arcade` per `LEGEND Game Center` sign in 2026-11-06 photo), and `s421_R30` (`FastPay`) in 2026 photos; `s421_R26` (`مەیلی تڕاڤڵ`) is blocked by a yellow bus in the 2026-08-18 photo so its 2025-11-01 date was kept. No missed shops.
- `right_06`: Checked (310–350 m). All listed shops checked; `s421_R34` (`کۆمپانیای ئەندازە`) upper-floor sign remains on its 2025-08-09 date because it is not clearly legible in 2026 photos. No missed shops.
- `right_07`: Checked (370–410 m). Added missed ground-floor venue `s421_R51` (`TWENTY-TWO NIGHT`, `amenity=bar`, `level=0`) directly below `Night to Night` in Talary Zarya (2026-11-06 photo at 390 m). Added OSM way `912436526` conflict question to `s421_R38` (`OSLO`).
- `right_08`: Checked (430–470 m). All listed shops checked; `s421_R44` (`XALIFA`) kept on 2025-12-18 because 450 m has no 2026 right-side front photo. No missed shops.
- `right_09`: Checked (490–530 m). Reassigned `s421_R45` (`تۆفیق حەلواچی`, `tourism=hotel`) from confectionery node `6294407287` to hotel node `14038741619`. No missed shops.
- `right_10`: Checked (550–590 m). Matched `s421_R47` (`HOTEL DILAN`) to OSM node `14064392601` and `s421_R48` (`Lanetwork`) to `5322467721` (kept 2025 date as 550 m right-side front photo is from 2025). Confirmed `s421_R49` (`بستنی گامێش`) and `s421_R50` (`بلیاردی زێوێ`) in 2026-08-18 photo. No missed shops.

## Left out
- `s421_R08` (`DINAM Advertising`, formerly upper floor at ~90–110 m right): removed because the facade area where the sign hung in 2025-12-17 is completely covered by silver metal cladding in the 2026-08-18 photo (`right_02`).
- Nearby OSM nodes that represent different or unverified places were intentionally not linked (`13158058501` كوخ الرمان, `4367706791` سەهۆڵەکە marketplace, `6566472186` بزمام, `5465325123` وەرشە ی کۆمپیتەر و مۆبایل, `7037190085` ملهى رودوس, `5604910175` Mad Motel, `5627242821` tatlisas).
