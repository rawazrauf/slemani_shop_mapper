import sys; sys.path.insert(0,'/tmp')
import json,numpy as np,datetime as dt,collections
from fin10 import F,D,road,ORDER
exec(open('/tmp/count.py').read().split("def proj")[1].join(["def proj",""]).split("day=lambda")[0]) if False else None
import math
def proj(s,X):
    P,SS=s['P'],s['S']; best=np.full(len(X),1e9); S0=np.zeros(len(X)); C0=np.zeros(len(X))
    for i in range(len(P)-1):
        d=P[i+1]-P[i]; L2=(d**2).sum()
        if L2<.01: continue
        t=np.clip(((X-P[i])@d)/L2,0,1); q=P[i]+t[:,None]*d; r=np.hypot(*(X-q).T); w=r<best; cr=d[0]*(X[:,1]-P[i][1])-d[1]*(X[:,0]-P[i][0]); best=np.where(w,r,best); S0=np.where(w,SS[i]+t*math.sqrt(L2),S0); C0=np.where(w,np.sign(cr)*r,C0)
    return S0,C0
day=lambda t:dt.datetime.fromtimestamp(t/1000,dt.UTC).date(); W=D['FWD']; SQ=D['SQ']; out=[]
for i,k in enumerate(ORDER,1):
    r=F[k]['r']; s=road[r['s']]; ix=np.nonzero(np.hypot(*(W[:,1:3]-np.array(r['c'])).T)<r['len']*.7+60)[0]; a,c=proj(s,W[ix][:,1:3]); sa,oL,oR=s['off']; on=(a>r['a']-5)&(a<r['b']+5)&(c>np.interp(a,sa,oR)-14)&(c<np.interp(a,sa,oL)+14)
    g=collections.defaultdict(list)
    for j in np.nonzero(on)[0]: g[day(W[ix[j],0])].append((float(a[j]-r['a']),int(W[ix[j],0]),SQ[int(W[ix[j],6])]))
    got=0; L=[]
    for d in sorted(g,reverse=True):
        v=sorted(g[d]); cov=len({int(x[0]//40) for x in v})/(r['len']/40); L.append((str(d),round(cov,2),len(v)))
        if cov>=.6 and got<2:
            ids=[]; last=-99
            for x,t,q in v:
                if x-last>=55: ids.append([q,t,round(x,1)]); last=x
            out.append(dict(n=i,side='F',day=str(d),ids=ids)); got+=1
    print(i,L[:5])
json.dump(out,open('/home/claude/slemani_shop_tools/data/probe.json','w')); print(len(out),sum(len(o['ids']) for o in out))
