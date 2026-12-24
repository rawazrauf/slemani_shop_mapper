"""python3 facade_strip.py <colmap work dir> <pieces.json> <name> [far] [up=x,y,z]  ->  strip/<name>.png + strip/<name>.json (+ .pkl for coordinate conversion)
Whole-road strip: COLMAP cameras -> building-front surface -> best photo per stretch -> max-flow seams -> OpenCV multi-band blending."""
import sys,json,os,pickle,time,numpy as np,cv2
from facade import Model,Flat; import ortho
W,pj,name=sys.argv[1:4]; UPC=next((list(map(float,a[3:].split(','))) for a in sys.argv[4:] if a.startswith('up=')),None); FAR="far" in sys.argv[4:]      # far: filmed from the other carriageway, so driving on goes to the right
CAP=16. if FAR else 10.5; PAD=4 if UPC else 0                # photos past the ends of a piece help near its joins; "pad": 0 where the next ones are badly solved
SW=dict(dmin=7.5,dmax=22.,bmax=14,reach=9) if FAR else {}; LIM=(8.5,19.) if FAR else (7,14.5); img=W+'/img/'; nm={int(n[:3]):n for n in os.listdir(img)}; PX=ortho.PX
G={}
for f in json.load(open('data/pilot_images_iphone.geojson'))['features']+json.load(open('data/pilot_images.geojson'))['features']:
    p=f['properties']; g=p.get('computed_geometry') or p.get('gps') or f['geometry']; c=g['coordinates'] if isinstance(g,dict) else g; G[str(p['id'])]=np.array([c[0]*111320*np.cos(np.radians(35.56)),c[1]*110950])
for r in json.load(open('data/extra_views.json')) if os.path.exists('data/extra_views.json') else []: G[r['id']]=np.array([r['c'][0]*111320*np.cos(np.radians(35.56)),r['c'][1]*110950])   # photos past the end of the road's corridor
def spaced(a,b,d=3.):                                       # leaves out photos taken while the car stood still
    o=[]
    for i in range(a,b+1):
        if i in nm and (not o or np.linalg.norm(G[nm[i][4:-4]]-G[o[-1][4:-4]])>d): o.append(nm[i])
    return o
TB=json.load(open(W+'/text.json')); ps=json.load(open(pj)); L=[]; t=time.time()
for q in ps:                                                # {"m": model no or "flat", "a": first photo, "b": last photo}
    M=Model(f"{q.get('dir',W)}/out3/{q['m']}",G,only=(q['a']-q.get('pad',PAD),q['b']+q.get('pad',PAD)),upc=UPC) if q['m']!='flat' else Flat(L[-1]['M'],spaced(q['a'],q['b']),G)
    M.sc=M.sdh(M.C)[0]; L.append(dict(q,M=M))
# where each piece starts and ends, in its own metres; consecutive pieces share a photo or are joined by GPS distance
for n,P in enumerate(L):
    M=P['M']; P['s']={i:v for i,v in zip(M.idx.tolist(),M.sc.tolist()) if P['a']<=i<=P['b']}
for n,P in enumerate(L):
    s=P['s']
    if n==0: P['sa']=min(s.values())-6
    if n<len(L)-1:
        N=L[n+1]; both=[i for i in s if i in N['s']]
        if both: i=both[len(both)//2]; P['sb']=s[i]; N['sa']=N['s'][i]; P['gap']=0
        else:
            i,j=max(s),min(N['s']); d=float(np.linalg.norm(G[nm[i][4:-4]]-G[nm[j][4:-4]])); R=9.
            if d<=2*R: P['sb']=s[i]+d/2; N['sa']=N['s'][j]-d/2; P['gap']=0
            else: P['sb']=s[i]+R; N['sa']=N['s'][j]-R; P['gap']=d-2*R
            P['join']=(i,j,round(d,1))
    else: P['sb']=max(s.values())+8; P['gap']=0
U=0; out=[]
for P in L:
    M=P['M']; use=[k for k in range(len(M.idx)) if P['sa']-CAP-.5<M.sc[k]<P['sb']+CAP+.5]; ph=[img+n for n in M.names]
    M.sweep(ph,use,P['sa']-1,P['sb']+1,**SW); 
    if P['m']!='flat': M.gentle(lim=LIM)
    if P.get('d'): M.soft=np.full(len(M.ms),float(P['d']))                          # kiosks standing in front of the wall: picture surface at a set distance
    pl=ortho.choose(M,ph,use,P['sa'],P['sb'],text={k:TB[M.names[k][:-4]] for k in use},cap=CAP); r,o=ortho.compose(M,ph,pl)
    P['plan']=[(int(M.idx[i]),round(a,2),round(b,2)) for i,a,b in pl]; P['U']=U; P['w']=r.shape[1]; out.append(r); print(P['m'],P['a'],P['b'],'join',P.get('join'),'gap',round(P['gap'],1),'wall',np.percentile(M.soft,[0,25,50,75,100]).round(1).tolist(),r.shape,len(pl),'photos used of',len(use),round(time.time()-t),flush=True)
    U+=r.shape[1]+int(round(P['gap']*PX))
    for a in ('V','LI','LT','DI','r'): 
        if hasattr(M,a): delattr(M,a)
H=out[0].shape[0]; S=np.full((H,U,3),(17,14,13),'u1')
for P,r in zip(L,out): S[:,P['U']:P['U']+P['w']]=r
S=S if FAR else S[:,::-1]                                   # seen from the road, driving on goes to the left
cv2.imwrite(f'strip/{name}.png',S,[cv2.IMWRITE_PNG_COMPRESSION,1]); pickle.dump([{k:P[k] for k in ('m','a','b','M','s','sa','sb','U','w','gap','plan')} for P in L],open(f'strip/{name}.pkl','wb'))
fx=lambda P,s: round(P['U']+(s-P['sa'])*PX) if FAR else round(U-1-(P['U']+(s-P['sa'])*PX)); own=[[*sorted((fx(P,b),fx(P,a))),nm[i][4:-4]] for P in L for i,a,b in P['plan']]      # which photo is shown where
gaps=[[P['U']+P['w'],P['U']+P['w']+int(round(P['gap']*PX))] if FAR else [U-1-(P['U']+P['w']+int(round(P['gap']*PX))),U-1-(P['U']+P['w'])] for P in L if P['gap']>1]
for P in L: P['x0'],P['dir']=(P['U'],1) if FAR else (U-1-P['U'],-1)
pickle.dump([{k:P[k] for k in ('m','a','b','M','s','sa','sb','U','w','gap','plan','x0','dir')} for P in L],open(f'strip/{name}.pkl','wb'))
json.dump(dict(w=U,h=H,px=PX,h1=ortho.H1,own=sorted(own),gaps=sorted(gaps)),open(f'strip/{name}.json','w')); print(S.shape,round(time.time()-t))
