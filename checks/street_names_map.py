import json,math,base64,html
from playwright.sync_api import sync_playwright
D=json.load(open('/home/claude/slemani_shop_tools/data/street_tags.json')); W={r['id']:r for r in D['roads']}
W_=1020; lo0,lo1,la0,la1=45.38945,45.40885,35.56575,35.57525; KX=90600; KY=110950; s=W_/((lo1-lo0)*KX); H=round((la1-la0)*KY*s)
xy=lambda p:((p[0]-lo0)*KX*s,(la1-p[1])*KY*s)
path=lambda g:'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in map(xy,g))
JE,TW,BAD,NO='#1769c4','#8b3fd1','#5f6875','#8a6d00'
img=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode()
font=lambda f:base64.b64encode(open(f,'rb').read()).decode()
k={'trunk':9,'secondary':6,'tertiary':5,'residential':3}; roads=''.join(f'<path d="{path(r["g"])}" stroke="#fff" stroke-width="{k.get(r["tags"]["highway"],2)+1}"/>' for r in D['roads'] if r['tags']['highway'] in k or r['tags']['highway'] in('service','secondary_link','primary_link','living_street','unclassified'))
def badge(lon,lat,t,c,dx,dy,r=20):
    x,y=xy((lon,lat)); X,Y=x+dx,y+dy
    return f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{X:.1f}" y2="{Y:.1f}" stroke="{c}" stroke-width="2.5"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{c}"/><rect x="{X-24:.1f}" y="{Y-18:.1f}" width="48" height="36" rx="7" fill="{c}" stroke="#fff" stroke-width="2.5"/><text x="{X:.1f}" y="{Y+9:.1f}" text-anchor="middle" font-size="25" font-weight="800" fill="#fff">{t}</text>'
def label(lon,lat,t,c,size=25,anchor='middle',rot=0,dx=0,dy=0):
    x,y=xy((lon,lat)); x+=dx; y+=dy
    return f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({rot} {x:.1f} {y:.1f})" text-anchor="{anchor}" font-size="{size}" font-weight="800" fill="{c}" stroke="#fff" stroke-width="6" paint-order="stroke" stroke-linejoin="round">{t}</text>'
def dot(lon,lat,t,c,dx=0,dy=0):
    x,y=xy((lon,lat)); x+=dx; y+=dy
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="#fff" stroke="{c}" stroke-width="4"/><text x="{x:.1f}" y="{y+9:.1f}" text-anchor="middle" font-size="25" font-weight="800" fill="{c}">{t}</text>'
S39=[(45.3983652,35.5696491,0,-48),(45.3988613,35.5695132,46,-52),(45.4005845,35.5690454,0,-48),(45.4016124,35.5687743,28,-50),(45.4038403,35.5681865,8,-48),(45.4046097,35.5676837,-6,52)]
S45=[(45.39846,35.57168,-36,-58),(45.40082,35.57347,52,34),(45.40156,35.57417,58,30)]
m=f'''<svg width="{W_}" height="{H}" viewBox="0 0 {W_} {H}"><rect width="100%" height="100%" fill="#dfe5ec"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">{roads}
<path d="{path(W[224096009]['g'])}" stroke="{NO}" stroke-width="5" stroke-dasharray="13 9"/><path d="{path(W[224096010]['g'])}" stroke="{NO}" stroke-width="5" stroke-dasharray="13 9"/>
<path d="{path(W[462555096]['g'])}" stroke="{JE}" stroke-width="8"/><path d="{path(W[1138708424]['g'])}" stroke="{JE}" stroke-width="8"/>
<path d="{path(W[224095984]['g'])}" stroke="{TW}" stroke-width="10"/><path d="{path(W[224100133]['g'])}" stroke="{TW}" stroke-width="10"/></g>
{''.join(badge(a,b,'39',JE,dx,dy) for a,b,dx,dy in S39)}{''.join(badge(a,b,'45',TW,dx,dy) for a,b,dx,dy in S45)}{badge(45.4071223,35.5668819,'45',BAD,-58,34)}{badge(45.39876,35.57175,'43',NO,62,-2)}
{label(45.3935,35.57005,'Jamal Erfan',JE,30,rot=15,dy=34)}{label(45.40075,35.5745,'Tawar',TW,30,dx=-62,dy=-14)}
{label(45.3950,35.5726,'Salahaddin Ayyubi',NO,25,rot=13,dy=-4)}{label(45.3905,35.5742,'Malik Mahmud Ring Road','#5b6675',20,'start',rot=0,dx=10)}{label(45.40335,35.57475,'Piramagrun','#5b6675',20,'start',dx=6,dy=8)}
{dot(45.3942,35.57052,'A',JE,14,-32)}{dot(45.40235,35.56848,'B',JE,-20,38)}{dot(45.39805,35.57045,'C',TW,-34,0)}{dot(45.3999,35.57285,'D',TW,34,30)}{dot(45.39625,35.57222,'E',NO,-6,42)}
</svg>'''
ar=lambda t:f'<b class="ku" dir="rtl">{t}</b>'
J=f'{ar("شەقامی جەمال عیرفان ٣٩")}<br>ref 39, name:ckb'; T=f'{ar("شەقامی تەوار 45")}<br><span class="badt">no ref, no name:ckb</span>'
rows=[('A','JE','Jamal Erfan, west of Tawar<br><i>0.7 km</i>',J,'no sign found',1),('B','JE','Jamal Erfan, east of Tawar<br><i>0.9 km</i>',J,'<span class="ok">39</span> on 6 signs<br><span class="bad">45</span> on a sign with an arrow',1),
('C','TW','Tawar, south part<br><i>0.2 km</i>',T,'no sign I can read',1),('D','TW','Tawar, north part<br><i>0.5 km</i>',T,'<span class="tw">45</span> on 3 signs',1),
('E','NO','Salahaddin Ayyubi',f'<span class="badt">no name, no number</span>',f'<span class="no">43</span> {ar("سەلاحەدینی ئەیوبی")}',1)]
col={'JE':JE,'TW':TW,'NO':NO}; tr=''
for a,c,n,o,g,sp in rows:
    tr+=f'<tr><td><span class="dot" style="color:{col[c]};border-color:{col[c]}">{a}</span></td><td>{n}</td>'+(f'<td{" rowspan=2" if sp==2 else ""}>{o}</td><td{" rowspan=2" if sp==2 else ""}>{g}</td>' if o else '')+'</tr>'
page=f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:I;font-weight:400;src:url(data:font/woff2;base64,{font('f_fontsource-inter/package/files/inter-latin-400-normal.woff2')})}}@font-face{{font-family:I;font-weight:600;src:url(data:font/woff2;base64,{font('f_fontsource-inter/package/files/inter-latin-600-normal.woff2')})}}@font-face{{font-family:I;font-weight:800;src:url(data:font/woff2;base64,{font('f_fontsource-inter/package/files/inter-latin-800-normal.woff2')})}}@font-face{{font-family:A;font-weight:700;src:url(data:font/woff2;base64,{font('f_fontsource-noto-sans-arabic/package/files/noto-sans-arabic-arabic-700-normal.woff2')})}}
body{{margin:0;width:1080px;background:#fff;font:400 26px/1.35 I,A,sans-serif;color:#18202b}}main{{padding:34px 30px 26px}}h1{{font-size:42px;line-height:1.15;margin:0 0 10px;font-weight:800;letter-spacing:-.5px}}p{{margin:0 0 20px}}svg{{display:block;border-radius:14px;font-family:I,A}}.ku{{font-family:A;font-weight:700;display:inline-block;unicode-bidi:isolate;white-space:nowrap;font-size:25px}}
.ph{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:20px 0}}figure{{margin:0;border:5px solid;border-radius:14px;overflow:hidden}}figure img{{display:block;width:100%;height:268px;object-fit:cover}}figcaption{{padding:9px 14px 11px;font-size:25px;line-height:1.3;color:#fff}}
table{{border-collapse:collapse;width:100%}}th{{text-align:left;font-size:23px;font-weight:600;color:#5b6675;padding:6px 10px}}td{{border-top:2px solid #dde3ea;padding:11px 10px;vertical-align:middle}}i{{font-style:normal;color:#5b6675;font-size:23px}}.dot{{display:inline-grid;place-items:center;width:38px;height:38px;border:4px solid;border-radius:50%;font-weight:800}}.ok,.bad,.tw,.no{{color:#fff;font-weight:800;border-radius:6px;padding:1px 9px;display:inline-block}}.ok{{background:{JE}}}.bad{{background:{BAD}}}.tw{{background:{TW}}}.no{{background:{NO}}}.badt{{color:#d92d20;font-weight:600}}footer{{font-size:20px;color:#5b6675;margin-top:16px}}</style><main>
<h1>Jamal Erfan and Tawar: OSM vs street signs</h1><p>Each badge is a sign in the photos. The blue signs number the road they stand on; signs with an arrow only show the way.</p>{m}
<div class="ph"><figure style="border-color:{JE};background:{JE}"><img src="{img('p39.jpg')}"><figcaption><b>Jamal Erfan: 39.</b> Six signs say this, and so does OSM.</figcaption></figure><figure style="border-color:{BAD};background:{BAD}"><img src="{img('pold.jpg')}"><figcaption><b>A sign with an arrow,</b> at the east end. It shows the way, so it doesn’t number this street.</figcaption></figure>
<figure style="border-color:{TW};background:{TW}"><img src="{img('p45.jpg')}"><figcaption><b>Tawar: 45.</b> Three signs say this, and so does OSM.</figcaption></figure><figure style="border-color:{NO};background:{NO}"><img src="{img('p43.jpg')}"><figcaption><b>Salahaddin Ayyubi: 43.</b> It has no name in OSM yet.</figcaption></figure></div>
<table><tr><th></th><th>Section</th><th>In OSM</th><th>On the signs</th></tr>{tr}</table>
<footer>Streets © OpenStreetMap contributors, 25 December 2026. Photos: rawaz85, Mapillary, CC BY-SA.</footer></main>'''
open('page.html','w').write(page)
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':800},device_scale_factor=2); g.goto('file:///home/claude/next_road/names/page.html'); g.wait_for_timeout(600); g.screenshot(path='street_names_jamal_erfan_tawar.png',full_page=True); print(H,g.evaluate('document.body.scrollHeight')); b.close()
