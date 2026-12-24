import sys; sys.path.insert(0,'/tmp')
import pickle,json,gzip,math,numpy as np,asyncio
from fin10 import D,road
KX,KY=111320*math.cos(math.radians(35.56)),110950
si,A,B,e=pickle.load(open('/tmp/run.pkl','rb')); s=road[si]; t,cov=pickle.load(open('/tmp/covout.pkl','rb')); sa,oL,oR=s['off']
at=lambda q:np.array([np.interp(A+q,s['S'],s['P'][:,0]),np.interp(A+q,s['S'],s['P'][:,1])])
def off(q,c):
    p,n=at(q),at(q+6)-at(q-6); n=n/np.hypot(*n); return p+c*np.array([-n[1],n[0]])
E_=lambda q,k:np.interp(A+q,sa,oL if k=='L' else oR)
med=lambda v:float(np.median(v))
eL,eR=med([E_(q,'L') for q in range(0,1316,20)]),med([E_(q,'R') for q in range(0,1316,20)])
C=json.load(gzip.open('/home/claude/slemani_shop_tools/data/city_buildings.json.gz')); RD=json.load(open('/home/claude/slemani_shop_tools/data/city_road_tags.json'))
mid=(at(0)+at(1316))/2; W,H=1400,1230; k=1.1; f=lambda p:(W/2+60+k*(p[0]-mid[0]),H/2+66-k*(p[1]-mid[1])); path=lambda X,z='':'M'+'L'.join('%.1f %.1f'%f(p) for p in X)+z
inb=lambda X:any(-60<f(p)[0]<W+60 and -60<f(p)[1]<H+60 for p in X)
rd=''.join(path(np.array(r['g'])*[KX,KY]) for r in RD if r['t']['highway']!='service' and inb(np.array(r['g'])*[KX,KY]))
op=''.join(path(np.array(b[3])*[KX,KY],'Z') for b in C['open'] if b[0]!='OpenStreetMap' and inb(np.array(b[3][:1])*[KX,KY])); om=''.join(path(np.array(b[2])*[KX,KY],'Z') for b in C['osm'] if inb(np.array(b[2][:1])*[KX,KY]))
g=''
for kk,edge,sg in (('L',eL,1),('R',eR,-1)):
    cl,wd=cov[kk]; c=edge+sg*20
    st=np.where(cl>0,2,np.where(wd>0,1,0)); i=0
    while i<len(t):
        j=i
        while j+1<len(t) and st[j+1]==st[i]: j+=1
        g+=f'<path d="{path([off(q,c) for q in np.linspace(t[i]-2.5,t[j]+2.5,max(3,(j-i)//2+2))])}" fill="none" stroke="{["#d62c1a","#7fb8ea","#0b5fb0"][st[i]]}" stroke-width="22"/>'; i=j+1
for n,(a,b) in e.items():
    a-=A;b-=A; b2=b-8 if n!=1 else b-45
    g+=f'<path d="{path([off(q,(eL+eR)/2) for q in np.linspace(a+6,b2,20)])}" fill="none" stroke="#e0341a" stroke-width="7"/>'; x,y=f(off((a+b2)/2,(eL+eR)/2)); g+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="24" fill="#e0341a" stroke="#fff" stroke-width="4"/><text x="{x:.0f}" y="{y+10:.0f}" text-anchor="middle" font-size="28" font-weight="800" fill="#fff">{n}</text>'
def lab(q,kk,txt,dx,dy,an):
    x,y=f(off(q,(eL+34) if kk=='L' else (eR-34))); return f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x+dx:.0f}" y2="{y+dy:.0f}" stroke="#17222c" stroke-width="2.5"/><text x="{x+dx+(8 if an=="start" else -8):.0f}" y="{y+dy+9:.0f}" text-anchor="{an}" font-size="27" font-weight="700" fill="#17222c" stroke="#f1ede4" stroke-width="8" paint-order="stroke" stroke-linejoin="round">{txt}</text>'
labels=json.loads(sys.argv[1]) if len(sys.argv)>1 else []
g+=''.join(lab(*l) for l in labels)
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,DejaVu Sans,sans-serif"><rect width="{W}" height="{H}" fill="#f1ede4"/><path d="{rd}" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round"/><path d="{op}" fill="#ddd7ca"/><path d="{om}" fill="#b9c9d6"/>{g}
<rect width="{W}" height="152" fill="#17222c"/><text x="36" y="56" font-size="38" font-weight="800" fill="#fff">Options 1, 2 and 5: both sides are filmed end to end</text>
<g font-size="27" fill="#fff" transform="translate(36 110)"><rect y="-16" width="54" height="20" fill="#3d96ea"/><text x="66" y="3">filmed from the frontage road</text><rect x="480" y="-16" width="54" height="20" fill="#a9d2f5"/><text x="546" y="3">only from the main road</text><text x="900" y="3" fill="#c6d0d8">2026 photos, no gaps</text></g>
<g transform="translate({W-70} {H-190})"><path d="M0-42L16 12 0 2-16 12Z" fill="#17222c"/><text y="42" text-anchor="middle" font-size="26" font-weight="800" fill="#17222c">N</text></g>
<g transform="translate({W-36-200*k:.0f} {H-34})"><path d="M0-8V6H{200*k:.0f}V-8" fill="none" stroke="#17222c" stroke-width="4"/><text x="{100*k:.0f}" y="-14" text-anchor="middle" font-size="25" font-weight="700" fill="#17222c">200 m</text></g><text x="36" y="{H-26}" font-size="21" fill="#5b6670">Roads and blue-grey buildings © OpenStreetMap contributors. Pale buildings: Microsoft.</text></svg>'''.replace('#0b5fb0','#1f7fd6').replace('#7fb8ea','#8fc4f2').replace('#3d96ea','#1f7fd6').replace('#a9d2f5','#8fc4f2')
open('/tmp/m2.html','w').write('<!DOCTYPE html><meta charset="utf-8"><body style="margin:0">'+svg)
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(); q=await b.new_page(viewport={'width':W,'height':H}); await q.goto('file:///tmp/m2.html'); await q.screenshot(path='/home/claude/next_road/ring_road_photo_coverage.png'); await b.close()
asyncio.run(m())
