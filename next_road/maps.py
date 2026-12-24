import pickle,json,gzip,math,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
KX,KY=111320*math.cos(math.radians(35.56)),110950
P=pickle.load(open('/tmp/pick.pkl','rb')); D=pickle.load(open('/tmp/sections.pkl','rb')); road={s['i']:s for s in D['roads']}
C=json.load(gzip.open('/home/claude/slemani_shop_tools/data/city_buildings.json.gz')); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
def ctr(L,k): return np.array([np.mean(b[k],0) for b in L])*[KX,KY]
co,cm=ctr(C['osm'],2),ctr(C['open'],3); allr=json.load(open('/home/claude/slemani_shop_tools/data/city_road_tags.json')); rc=[np.array(r['g'])*[KX,KY] for r in allr]; rb=np.array([[*q.min(0),*q.max(0)] for q in rc]); S=D['S']; SI=D['SIDE']; poi=np.array([[p[2]*KX,p[3]*KY] for p in D['POI']])
def draw(r,W=760,H=430,num=''):
    s=road[r['s']]; q=np.linspace(r['a'],r['b'],40); L=np.c_[np.interp(q,s['S'],s['P'][:,0]),np.interp(q,s['S'],s['P'][:,1])]; c=(L[0]+L[-1])/2; d=L[-1]-L[0]; th=math.atan2(d[1],d[0]); R=np.array([[math.cos(th),math.sin(th)],[-math.sin(th),math.cos(th)]]); k=(W-60)/max(np.ptp(((L-c)@R.T)[:,0]),200)
    f=lambda X:[(W/2+k*x,H/2+10-k*y) for x,y in (np.asarray(X)-c)@R.T]; im=Image.new('RGB',(W,H),'#f4f2ec'); dr=ImageDraw.Draw(im); rad=W/k*.7
    for i in np.nonzero(np.hypot(*(cm-c).T)<rad)[0]: dr.polygon(f(np.array(C['open'][i][3])*[KX,KY]),fill='#d8d4c8',outline='#c2bdae')
    for i in np.nonzero(np.hypot(*(co-c).T)<rad)[0]: dr.polygon(f(np.array(C['osm'][i][2])*[KX,KY]),fill='#7fa8d8',outline='#3f6ea8')
    for i in np.nonzero((rb[:,0]<c[0]+rad)&(rb[:,2]>c[0]-rad)&(rb[:,1]<c[1]+rad)&(rb[:,3]>c[1]-rad))[0]:
        hw=allr[i]['t']['highway']; dr.line(f(rc[i]),fill='#ffffff' if hw!='service' else '#ececec',width=9 if hw in('trunk','primary','secondary','tertiary') else 5); dr.line(f(rc[i]),fill='#8a8a8a',width=1)
    dr.line(f(L),fill='#e07020',width=3)
    for kk,col in ((0,'#0a9050'),(1,'#9040c0')):
        a,t,q_,sq,dist,ix=s['PHS'][kk]; dd=r['side'][kk]['date']
        import datetime as dt
        for i in ix[(a>=r['a'])&(a<=r['b'])]:
            if dd and dt.datetime.fromtimestamp(SI[i,0]/1000,dt.UTC).date()==dd: x,y=f([SI[i,1:3]])[0]; dr.point([(x,y),(x+1,y),(x,y+1),(x+1,y+1)],fill=col)
    for i in np.nonzero(np.hypot(*(S[:,:2]-c).T)<rad)[0]: x,y=f([S[i,:2]])[0]; dr.ellipse([x-2,y-2,x+2,y+2],fill='#d02020')
    for i in np.nonzero(np.hypot(*(poi-c).T)<rad)[0]: x,y=f([poi[i]])[0]; dr.rectangle([x-2,y-2,x+2,y+2],fill='#103080')
    dr.rectangle([0,0,W,18],fill='#222'); dr.text((4,1),f"{num} {r['name'] or r['ways'][0]} {r['hw']} {r['len']:.0f}m signs R{r['side'][0]['new']} L{r['side'][1]['new']} osm {r['side'][0]['osmf']:.0%}/{r['side'][1]['osmf']:.0%}  R(below) {r['side'][0]['date']} L {r['side'][1]['date']}",fill='white',font=F); return im
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); T=[draw(r,num=str(a+i+1)) for i,r in enumerate(P[a:b])]; cols=2; g=Image.new('RGB',(760*cols+6,436*math.ceil(len(T)/cols)),'black')
    for i,t in enumerate(T): g.paste(t,((i%cols)*766,(i//cols)*436))
    g.save(sys.argv[3],quality=88)
