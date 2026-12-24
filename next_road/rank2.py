import pickle,numpy as np,datetime as dt,collections,math,json,sys
R=pickle.load(open('/tmp/rows.pkl','rb')); D=pickle.load(open('/tmp/sections.pkl','rb')); TOD=dt.date(2026,12,24); KX,KY=111320*math.cos(math.radians(35.56)),110950
J39=[s for s in D['roads'] if any(D['R'][k]['id'] in (462555096,1138708424) for k in s['w'])]
P=json.load(open('/home/claude/slemani_shop_mapper/data.json')); Q=json.load(open('/home/claude/slemani_shop_mapper/south/data.json')); sh=np.array([[q['ll'][1]*KX,q['ll'][0]*KY] for q in P['shops']+Q['shops']])
from scipy.spatial import cKDTree
S=D['S']; T=cKDTree(sh); d,_=T.query(S[:,:2],distance_upper_bound=25); n=(d<25)&(S[:,3]>=1780272000000); print('Road 39: shops',len(sh),'signs near them',n.sum(),'signs per shop',round(n.sum()/len(sh),2))
SPS=n.sum()/len(sh)
on39=np.vstack([s['P'] for s in J39]); 
def dens(P): 
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.linspace(0,s[-1],int(s[-1]//10)+2); return np.c_[np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])]
L39=[np.array([[a*KX,b*KY] for a,b in r['g']]) for r in D['R'] if r['id'] in (462555096,1138708424)]; T39=cKDTree(np.vstack([dens(x) for x in L39])); 
def score(r):
    x=r['side']; L=r['len']; r['shops']=[y['new']/SPS for y in x]; ds=sum(r['shops'])/L*100; mn=min(r['shops'])/L*100
    shops=.7*min(1,ds/22)+.3*min(1,mn/6)
    age=[(TOD-y['date']).days for y in x]; rec=np.mean([np.clip(1-(a-20)/200,0,1) for a in age]); q=np.mean([np.clip((y['q']-.5)/.2,0,1) for y in x]); sp=np.mean([np.clip(y['n']/L*4.5,0,1) for y in x]); ps=np.mean([min(1,y['passes']/3) for y in x])
    photo=.45*rec+.25*q+.2*sp+.1*ps
    on=sum(y['onb'] for y in x)/max(1,sum(y['new'] for y in x)); fr=np.mean([y['osmf'] for y in x]); osm=.6*on+.4*fr
    dv=0
    for y in x:
        p=sorted({r['a'],r['b'],*[j[0] for j in y['J']]}); g=np.diff(p); big=g.max(); dv+=.5*np.clip((250-big)/130,0,1)
    r.update(ds=ds,photo=photo,osm=osm,onb=on,div=dv,shp=shops,rec=rec); return .28*shops+.32*photo+.22*min(1,osm/.6)+.18*dv+.04*(L>=400)
if __name__=='__main__':
    C=[r for r in R if 340<=r['len']<=500 and all(y['date'] and y['new']>=10 for y in r['side']) and T39.query([r['c']])[0][0]>60]
    for r in C: r['score']=score(r)
    C.sort(key=lambda r:-r['score']); pick=[]
    for r in C:
        if any(math.dist(q['c'],r['c'])<330 for q in pick): continue
        pick.append(r)
        if len(pick)>=48: break
    pickle.dump(pick,open('/tmp/pick.pkl','wb')); print(len(C),'sections pass')
    for n,r in enumerate(pick): print(n+1,f"{r['score']:.2f} shp{r['shp']:.2f} ph{r['photo']:.2f} osm{r['osm']:.2f} div{r['div']:.2f}",(r['name'] or '-')[:24],r['hw'][:5],round(r['len']),f"W{r['off'][0]-r['off'][1]:.0f}",f"shops~{r['shops'][0]:.0f}+{r['shops'][1]:.0f}",f"onb {r['onb']:.0%} b{r['side'][0]['osmb']}+{r['side'][1]['osmb']}/{r['side'][0]['openb']}+{r['side'][1]['openb']}",f"st {len(r['side'][0]['J'])}+{len(r['side'][1]['J'])}",f"{r['side'][0]['date']:%d%b} {r['side'][1]['date']:%d%b} q{r['side'][0]['q']:.2f}/{r['side'][1]['q']:.2f} n{r['side'][0]['n']}/{r['side'][1]['n']} p{r['side'][0]['passes']}/{r['side'][1]['passes']}",'poi',len(r['poi']),f"{r['c'][1]/KY:.4f},{r['c'][0]/KX:.4f}",r['ways'][0])
