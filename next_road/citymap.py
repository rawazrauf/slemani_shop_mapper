import json,math,asyncio
P=json.load(open('/tmp/page.json')); RD=json.load(open('/home/claude/slemani_shop_tools/data/city_road_tags.json')); PR=json.load(open('/home/claude/slemani_shop_tools/data/pilot_road_39.geojson'))
kx=math.cos(math.radians(35.56))*111.32; ky=110.95; X0,X1,Y1=45.3725,45.4685,35.6135; W=1400; S=W/((X1-X0)*kx); H=1330; pt=lambda x,y:((x-X0)*kx*S,(Y1-y)*ky*S)
st={'trunk':(13,'#f4c98a'),'primary':(9,'#fff'),'secondary':(7,'#fff'),'tertiary':(4.5,'#fff'),'residential':(1.6,'#fff'),'unclassified':(1.6,'#fff'),'living_street':(1.6,'#fff')}; order=['residential','unclassified','living_street','tertiary','secondary','primary','trunk']
def path(g): return 'M'+'L'.join('%.1f %.1f'%pt(*q) for q in g)
roads=''
for casing in (1,0):
    for h in order:
        w,c=st[h]
        if casing and w<4: continue
        L=[r['g'] for r in RD if r['t']['highway'].replace('_link','')==h]; d=''.join(path(g) for g in L if any(-40<pt(*q)[0]<W+40 and -40<pt(*q)[1]<H+40 for q in (g[0],g[len(g)//2],g[-1])))
        roads+=f'<path d="{d}" fill="none" stroke="{"#c9c2b4" if casing else c}" stroke-width="{w+2.5 if casing else w}" stroke-linecap="round" stroke-linejoin="round"/>'
N={2:('Piramagrun*',-74,18,'end'),1:('Galawezh',-70,-44,'end'),5:('Kamyaran',-20,-84,'end'),3:('Besarani',-6,-78,'start'),4:('Out: construction',16,72,'start'),29:('Qasimlo St',-12,86,'start'),14:('Salim St, Harem',-60,62,'end'),10:('Shekh Salam',-6,80,'end'),32:('Ali Mardan St',88,22,'start'),16:('Nali St',50,62,'start')}
mk=''
for i,o in enumerate(P['opts'],1): mk+=f'<path d="{path(o["line"])}" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round"/><path d="{path(o["line"])}" fill="none" stroke="{"#8c8578" if i==3 else "#e0341a"}" stroke-width="14" stroke-linecap="round"/>'
for i,o in enumerate(P['opts'],1):
    x,y=pt(*o['line'][4]); nm,dx,dy,an=N[o['n']]; r=29 if i!=2 else 35; cx,cy=x+dx,y+dy; tx=cx+(r+10)*(1 if an=='start' else -1)
    mk+=f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{cx:.0f}" y2="{cy:.0f}" stroke="#17222c" stroke-width="3"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{"#e0341a" if i==2 else "#8c8578" if i==3 else "#17222c"}" stroke="#fff" stroke-width="4"/><text x="{cx:.0f}" y="{cy+11:.0f}" text-anchor="middle" font-size="{32 if i<10 else 29}" font-weight="800" fill="#fff">{i}</text><text x="{tx:.0f}" y="{cy+10:.0f}" text-anchor="{an}" font-size="29" font-weight="700" fill="#17222c" stroke="#ebe6dc" stroke-width="8" paint-order="stroke" stroke-linejoin="round">{nm}</text>'
r39=PR['features'][0]['geometry']['coordinates']; a,b=pt(*r39[len(r39)//2][:2])
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+70}" viewBox="0 0 {W} {H+70}" font-family="Inter,DejaVu Sans,sans-serif"><rect width="{W}" height="{H+70}" fill="#ebe6dc"/>{roads}<path d="{path([q[:2] for q in r39])}" fill="none" stroke="#1769b5" stroke-width="13" stroke-linecap="round"/><text x="{a+20:.0f}" y="{b-38:.0f}" font-size="27" font-weight="700" fill="#1769b5" stroke="#ebe6dc" stroke-width="8" paint-order="stroke">Road 39 (current)</text>{mk}
<text x="985" y="556" font-size="26" font-weight="600" fill="#8a5a12" stroke="#ebe6dc" stroke-width="8" paint-order="stroke">Ring Road</text><g transform="translate({W-70} 90)"><path d="M0-52L20 14 0 2-20 14Z" fill="#17222c"/><text y="48" text-anchor="middle" font-size="28" font-weight="800" fill="#17222c">N</text></g>
<g transform="translate(40 {H-40})"><rect x="-16" y="-44" width="{S+32:.0f}" height="66" fill="#ebe6dc" opacity=".85"/><path d="M0-8V6H{S:.0f}V-8" fill="none" stroke="#17222c" stroke-width="4"/><text x="{S/2:.0f}" y="-14" text-anchor="middle" font-size="26" font-weight="700" fill="#17222c">1 km</text></g>
<rect y="{H}" width="{W}" height="70" fill="#17222c"/><text x="40" y="{H+45}" font-size="26" fill="#fff">2 is my pick now. * Roadworks at one end, 7-9 November</text><text x="{W-40}" y="{H+45}" text-anchor="end" font-size="22" fill="#c6d0d8">Roads © OpenStreetMap contributors</text></svg>'''
open('/tmp/m.html','w').write('<!DOCTYPE html><meta charset="utf-8"><body style="margin:0">'+svg)
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); g=await b.new_page(viewport={'width':W,'height':H+70}); await g.goto('file:///tmp/m.html'); await g.screenshot(path='/home/claude/next_road/slemani_next_road_options.png'); await b.close()
asyncio.run(m())
