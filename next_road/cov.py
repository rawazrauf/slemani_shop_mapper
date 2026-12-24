import sys; sys.path.insert(0,'/tmp')
import pickle,json,math,numpy as np,datetime as dt,collections
from fin10 import F,D,road
KX,KY=111320*math.cos(math.radians(35.56)),110950; P=json.load(open('/tmp/page.json')); L={i:np.array(o['line'])*[KX,KY] for i,o in enumerate(P['opts'],1)}
def proj(s,X):
    P_,SS=s['P'],s['S']; best=np.full(len(X),1e9); S0=np.zeros(len(X)); C0=np.zeros(len(X)); B=np.zeros(len(X))
    for i in range(len(P_)-1):
        d=P_[i+1]-P_[i]; L2=(d**2).sum()
        if L2<.01: continue
        t=np.clip(((X-P_[i])@d)/L2,0,1); q=P_[i]+t[:,None]*d; r=np.hypot(*(X-q).T); w=r<best; cr=d[0]*(X[:,1]-P_[i][1])-d[1]*(X[:,0]-P_[i][0]); best=np.where(w,r,best); S0=np.where(w,SS[i]+t*math.sqrt(L2),S0); C0=np.where(w,np.sign(cr)*r,C0); B=np.where(w,math.degrees(math.atan2(d[0],d[1])),B)
    return S0,C0,B
c=[]
for s in D['roads']:
    m=max(np.abs(proj(s,L[k])[1]).max() for k in (1,2,5))
    if m<60: c.append((m,s['S'][-1],s['i'],s['ow'],len(s['fam'])))
print(sorted(c)[:6]); s=road[sorted(c)[0][2]]
e={k:sorted((float(proj(s,L[k][:1])[0][0]),float(proj(s,L[k][-1:])[0][0]))) for k in (1,2,5)}; print(e)
A,B=min(v[0] for v in e.values()),max(v[1] for v in e.values()); print('stretch',round(B-A),'m'); sa,oL,oR=s['off']; print('road edges',np.round(np.interp(np.linspace(A,B,14),sa,oL)),np.round(np.interp(np.linspace(A,B,14),sa,oR)))
pickle.dump((s['i'],A,B,e),open('/tmp/run.pkl','wb'))
S=D['SIDE']; near=np.nonzero((S[:,1]>s['P'][:,0].min()-100)&(S[:,1]<s['P'][:,0].max()+100)&(S[:,2]>s['P'][:,1].min()-100)&(S[:,2]<s['P'][:,1].max()+100))[0]
a,cc,b=proj(s,S[near][:,1:3]); gl,gr=np.interp(a,sa,oL),np.interp(a,sa,oR); look=(S[near][:,3]-b)%360; on=(a>A-10)&(a<B+10)&(cc>gr-14)&(cc<gl+14); day=np.array([str(dt.datetime.fromtimestamp(t/1000,dt.UTC).date()) for t in S[near][:,0]])
bins=np.arange(A+2.5,B,5); out={}
Z=D['S']; sz,cz,_=proj(s,Z[:,:2]); 
def front(k):                                              # where the shop signs stand, metres across, every 5 m
    g=np.interp(sz,sa,oL if k=='L' else oR); m=(sz>A-60)&(sz<B+60)&((cz>g+3)&(cz<g+36) if k=='L' else (cz<g-3)&(cz>g-36)); x,y=sz[m],cz[m]; o=[]
    for b_ in bins: w=np.abs(x-b_)<30; o.append(np.median(y[w]) if w.sum()>4 else np.nan)
    o=np.array(o); ok=~np.isnan(o); return np.interp(bins,bins[ok],o[ok])
for nm,k in (('R',90),('L',270)):
    w=on&(np.abs(look-k)<40); dist=np.where(k==90,cc-gr,gl-cc); print('== side',nm,'photos',int(w.sum()),'since June',int((w&(day>='2026-06')).sum()))
    fr=front(nm); cl=np.zeros(len(bins),int); wd=np.zeros(len(bins),int)
    for d in sorted(set(day[w])):
        z=np.sort(a[w&(day==d)]); v=dist[w&(day==d)]
        if len(z)<3: continue
        j=np.clip(np.searchsorted(z,bins),1,len(z)-1); cv=np.minimum(abs(z[j]-bins),abs(z[j-1]-bins))<=6; q=np.sort(np.c_[a[w&(day==d)],v],axis=0) if 0 else None
        o=np.argsort(a[w&(day==d)]); av,vv=a[w&(day==d)][o],cc[w&(day==d)][o]; near_=np.abs(np.interp(bins,av,vv)-fr); print('  ',d,f'{cv.mean():.0%}','median metres to the signs',round(float(np.median(near_[cv])),1) if cv.any() else None)
        if d>='2026-06': cl+=cv&(near_<22); wd+=cv&(near_>=22)
    out[nm]=(cl,wd); 
    def runs(m):
        r=[];st=None
        for i,x in enumerate(list(m)+[False]):
            if x and st is None: st=i
            if not x and st is not None: r.append((round(bins[st]-A-2.5),round(bins[i-1]-A+2.5))); st=None
        return [q for q in r if q[1]-q[0]>=10]
    print('  2026: any view',f'{((cl+wd)>0).mean():.0%}','close view',f'{(cl>0).mean():.0%}','two or more days',f'{((cl+wd)>1).mean():.0%}','no close view at',runs(cl==0),'no view at',runs((cl+wd)==0))
pickle.dump((bins-A,out),open('/tmp/covout.pkl','wb'))
