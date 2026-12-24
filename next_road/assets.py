import sys; sys.path.insert(0,'/tmp')
import pickle,json,gzip,glob,os,math,base64,io,datetime as dt
import numpy as np, cv2
from PIL import Image
from fin10 import F,D,road,ORDER,fronts
KX,KY=111320*math.cos(math.radians(35.56)),110950; J=json.load(open('/tmp/pv/probe.json')); C=json.load(gzip.open('/home/claude/slemani_shop_tools/data/city_buildings.json.gz')); RD=json.load(open('/home/claude/slemani_shop_tools/data/city_road_tags.json')); CR=pickle.load(open('/tmp/cross.pkl','rb')); LEG=pickle.load(open('/tmp/leg.pkl','rb'))
b64=lambda im,q: 'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()).decode()
rc=[np.array(r['g'])*[KX,KY] for r in RD]; rb=np.array([[*q.min(0),*q.max(0)] for q in rc]); ob=[np.array(b[2])*[KX,KY] for b in C['osm']]; mb=[np.array(b[3])*[KX,KY] for b in C['open']]; oc=np.array([q.mean(0) for q in ob]); mc=np.array([q.mean(0) for q in mb]); S=D['S']
drv={(d['n'],d['side'],d['day']):d for d in J['drives']}
def minimap(n):
    r=F[n]['r']; s=road[r['s']]; q=np.linspace(r['a'],r['b'],30); L=np.c_[np.interp(q,s['S'],s['P'][:,0]),np.interp(q,s['S'],s['P'][:,1])]
    c=(L[0]+L[-1])/2; d=L[-1]-L[0]; d=d if d[0]>0 else -d; th=math.atan2(d[1],d[0]); R=np.array([[math.cos(th),math.sin(th)],[-math.sin(th),math.cos(th)]]); W,H=700,300; k=640/np.linalg.norm(d); k=min(k,1.65); pt=lambda X:[(W/2+k*x,H/2-k*y) for x,y in (np.atleast_2d(X)-c)@R.T]
    rad=W/k*.62; p=lambda X,z='':'M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in pt(X))+z; near=lambda A:np.nonzero(np.hypot(*(A-c).T)<rad)[0]
    return dict(roads=[p(rc[i]) for i in np.nonzero((rb[:,0]<c[0]+rad)&(rb[:,2]>c[0]-rad)&(rb[:,1]<c[1]+rad)&(rb[:,3]>c[1]-rad))[0] if RD[i]['t']['highway'] not in('service',)], open=''.join(p(mb[i],'Z') for i in near(mc) if C['open'][i][0]!='OpenStreetMap'), osm=''.join(p(ob[i],'Z') for i in near(oc)), line=p(L), signs=[[round(x),round(y)] for x,y in pt(S[near(S[:,:2])][:,:2]) if 0<x<W and 0<y<H], north=round(math.degrees(th)))
def pics(n):
    r=F[n]['r']; ph=[]; cr=[]
    for side in 'RL':
        ds=sorted(k for k in drv if k[0]==n and k[1]==side); best=max(ds,key=lambda k:LEG[k]['med']*(1-LEG[k]['none']) if LEG[k]['dist']<14 or len(ds)==1 else 40*(1-LEG[k]['none'])); new=max(ds,key=lambda k:k[2])
        A={round(a):i for i,a in drv[best]['ids']}; L=[]
        for f in glob.glob(f'/tmp/pv/{n}_{side}_{best[2]}/p*.jpg'):
            a=int(os.path.basename(f)[1:-4]); i=A.get(a); bx=J['signs'].get(i) or []; L.append((sum((b[2]-b[0])*(b[3]-b[1]) for b in bx if .1<(b[0]+b[2])/2<.9)*100+len(bx)*.3,a,f))
        L.sort(reverse=True); got=[]
        for s_,a,f in L:
            if all(abs(a-x)>90 for x,_ in got): got.append((a,f))
            if len(got)==2: break
        for a,f in sorted(got):
            im=cv2.imread(f); im=im[:int(im.shape[0]*(.84 if im.shape[1]/im.shape[0]>1.5 else .78))]; im=cv2.resize(im,(620,round(im.shape[0]*620/im.shape[1])),interpolation=cv2.INTER_AREA); ph.append(dict(d=best[2],s=side,u=b64(im,66)))
        K=[]
        for k in ds:
            for f in glob.glob(f'/tmp/pv/{n}_{side}_{k[2]}/s*.jpg'):
                im=cv2.imread(f); h,w=im.shape[:2]
                if w<200 or h<70 or w/h>5.2 or w/h<1.1: continue
                g=cv2.cvtColor(im,6); g=cv2.resize(g,(round(w*120/h),120)); K.append((cv2.Laplacian(g,cv2.CV_64F).var()**.5*min(1,h/160)*min(1,w/420)*g.std()/50,int(os.path.basename(f)[1:5].replace('-','0')),f))
        K.sort(reverse=True); g2=[]
        for s_,a,f in K:
            if all(abs(a-x)>32 for x,_ in g2): g2.append((a,f))
            if len(g2)==4: break
        for a,f in sorted(g2):
            im=cv2.imread(f); im=cv2.resize(im,(round(im.shape[1]*96/im.shape[0]),96),interpolation=cv2.INTER_AREA); cr.append(b64(im,72))
    return ph,cr
out=[]
for n in ORDER:
    o=F[n]; r=o['r']; s=road[r['s']]; ph,cr=pics(n); fr=fronts(n); gaps=[]
    for y in r['side']: p=sorted({r['a'],r['b'],*[j[0] for j in y['J']]}); gaps.append(round(float(np.diff(p).max())))
    lines=lambda y:len([1 for j in y['J']]); q=(r['a']+r['b'])/2; la,lo=float(np.interp(q,s['S'],s['P'][:,1]))/KY,float(np.interp(q,s['S'],s['P'][:,0]))/KX
    out.append(dict(n=n,score=round(o['score']),len=round(r['len']),p=[round(100*o[k]) for k in ('ph','bl','div','yld')],shops=sum(o['shops']),mapped=sum(a for a,_ in fr),front=sum(b for _,b in fr),on=round(100*r['onb']),streets=[lines(y) for y in r['side']],gap=max(gaps),drives=[sorted({k[2] for k in drv if k[0]==n and k[1]==sd}) for sd in 'RL'],poi=len(r['poi']),lat=round(la,5),lon=round(lo,5),map=minimap(n),ph=ph,cr=cr,line=[[round(float(np.interp(a,s['S'],s['P'][:,0])/KX),5),round(float(np.interp(a,s['S'],s['P'][:,1])/KY),5)] for a in np.linspace(r['a'],r['b'],8)]))
    print(n,out[-1]['score'],out[-1]['shops'],out[-1]['mapped'],out[-1]['front'],out[-1]['streets'],out[-1]['gap'],out[-1]['drives'],len(ph),len(cr),out[-1]['poi'])
# the city: main roads only
main=[]
for r in RD:
    h=r['t']['highway']
    if h in('trunk','primary','secondary','tertiary'):
        g=r['g']; main.append([{'trunk':3,'primary':2,'secondary':1,'tertiary':0}[h],[[round(x,5),round(y,5)] for x,y in (g if len(g)<6 else g[::3]+[g[-1]])]])
json.dump(dict(opts=out,main=main),open('/tmp/page.json','w'),ensure_ascii=False); print(os.path.getsize('/tmp/page.json')/1e6,'MB')
