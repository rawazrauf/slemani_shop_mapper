"""Rank the roads of Slemani by Mapillary store signs, and show which already have side-facing drives. Needs data/city_store_signs.json, data/city_road_tags.json and /tmp/city_images.json (city_scan.py)."""
import json,math,numpy as np,collections,datetime as dt
from scipy.spatial import cKDTree
KX,KY=111320*math.cos(math.radians(35.56)),110950
R=[r for r in json.load(open('data/city_road_tags.json'))]; P=[];W=[]
for k,r in enumerate(R):
    g=[(x*KX,y*KY) for x,y in r['g']]
    for a,b in zip(g,g[1:]):
        L=math.dist(a,b); n=max(1,int(L//4))
        for j in range(n): P.append((a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n)); W.append((k,math.atan2(b[0]-a[0],b[1]-a[1]),L/n))
T=cKDTree(P); nm=lambda r:r['t'].get('name:en') or r['t'].get('name') or r['t'].get('ref') or ''
key=[(nm(r) or f"way {r['id']}") for r in R]
S=json.load(open('data/city_store_signs.json')); d,j=T.query([(s[0]*KX,s[1]*KY) for s in S],distance_upper_bound=35); cnt=collections.Counter(); rec=collections.Counter()
for q,(dd,i) in enumerate(zip(d,j)):
    if dd<35: cnt[key[W[i][0]]]+=1; rec[key[W[i][0]]]+=(S[q][3] or 0)>1.78e12
Ln=collections.Counter()
for k,a,l in W: Ln[key[k]]+=l
I=json.load(open('/tmp/city_images.json')); g=collections.defaultdict(list)
for lo,la,c,t,a,s,q in I:
    if c=='1706645850736221' and a is not None: g[s].append((t,lo*KX,la*KY,a,q))
cls=collections.Counter(); side=collections.defaultdict(set); new=collections.defaultdict(int); ph=collections.Counter(); qual=collections.defaultdict(list); drv=[]
for s,L in g.items():
    L.sort(); o=[]
    for p,q in zip(L,L[3:]):
        dx,dy=q[1]-p[1],q[2]-p[2]
        if 4<math.hypot(dx,dy)<60 and q[0]-p[0]<20000: o.append((p[3]-math.degrees(math.atan2(dx,dy)))%360)
    if len(o)<5: cls['too short or still']+=1; continue
    z=np.exp(1j*np.radians(o)).mean(); a=math.degrees(np.angle(z))%360; m='mixed' if abs(z)<.6 else 'forward' if a<45 or a>315 else 'right' if a<135 else 'left' if a>=225 else 'back'; cls[m]+=1; ph[m]+=len(L)
    for x in L: qual[m].append(x[4])
    if m in('right','left'):
        dd,ii=T.query([(x[1],x[2]) for x in L],distance_upper_bound=20)
        for x,D,i in zip(L,dd,ii):
            if D<20:
                k,b,l=W[i]; hd=(x[3]-math.degrees(b))%360; sd='A' if hd<180 else 'B'      # which side of the road line it looks at
                side[key[k],sd].add(int(i)); new[key[k],sd]=max(new[key[k],sd],x[0])
print('drives',cls,'photos',ph); print({m:round(float(np.median(q)),2) for m,q in qual.items()})
A={}
for (k,sd),s in side.items(): A[k,sd]=sum(W[i][2] for i in s)*1.0
out=[]
print('road | length m | store signs | per 100 m | side photos: share of road seen, each side | newest')
for k,n in cnt.most_common(45):
    L=Ln[k]; cov=[min(1,A.get((k,s),0)*1.3/L) for s in 'AB']; nw=max(new.get((k,s),0) for s in 'AB'); print(f"{k[:46]} | {L:.0f} | {n} | {100*n/L:.0f} | {cov[0]:.0%} {cov[1]:.0%} | {dt.date.fromtimestamp(nw/1000) if nw else '-'}")
tot=sum(cnt.values()); r39=[k for k in cnt if '39' in k or 'Jamal' in k]; print(tot,{k:cnt[k] for k in r39}); a=collections.Counter(cnt.values()); print('roads with >=20 signs',sum(v>=20 for v in cnt.values()))
