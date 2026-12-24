import json,numpy as np,base64,pickle,collections,datetime as dt
def crossings(L):                       # L: list of (metres along, [boxes]) in order along the street; signs that pass the middle of the picture
    tot=0; sh=[]
    A=[(a,[b for b in B if b[2]-b[0]>.012 and b[3]-b[1]>.008]) for a,B in L]
    S=[]
    for (a,B),(a2,B2) in zip(A,A[1:]):
        d=[]
        for b in B:
            for c in B2:
                h,h2=b[3]-b[1],c[3]-c[1]
                if abs((b[1]+b[3])/2-(c[1]+c[3])/2)<.06 and .7<h/h2<1.43 and .6<(b[2]-b[0])/(c[2]-c[0])<1.67 and 1<abs(a2-a)<20: d.append(((c[0]+c[2])-(b[0]+b[2]))/2/abs(a2-a))
        S+=d
    S=np.array(S)
    if len(S)<10: return 0,0
    h,e=np.histogram(S,bins=np.arange(-.12,.121,.006)); k=h.argmax(); m=np.median(S[(S>e[k]-.012)&(S<e[k+1]+.012)]); sp=abs(m)
    for n,(a,B) in enumerate(A):
        l=(a-A[n-1][0])/2 if n else 0; r=(A[n+1][0]-a)/2 if n+1<len(A) else 0; w=min(sp*(l+r),.5)
        tot+=sum(abs((b[0]+b[2])/2-.5)<w/2 for b in B)
    return tot,sp
if __name__=='__main__':
    import mapbox_vector_tile as mvt
    # yardstick: Road 39 south, 15 Oct 2026 drive, 130 shops
    T='/home/claude/slemani_shop_tools/'; D=json.load(open(T+'data/mly_store_detections_south.json')); F=json.load(open(T+'walk/south_2026_frames.json'))
    def box(g):
        l=list(mvt.decode(base64.b64decode(g)).values())[0]; P=[p for f in l['features'] for r in f['geometry']['coordinates'] for p in (r if isinstance(r[0],(list,tuple)) else [r])]; x=[p[0]/l['extent'] for p in P]; y=[1-p[1]/l['extent'] for p in P]; return [min(x),min(y),max(x),max(y)]
    for keys in (("CJI","0Bs","toK","GeP"),("Ttz","TuO"),("vUr",)):
        L=sorted((v[1],[box(q['g']) for q in D.get(i,[])]) for i,v in F.items() if v[0][:3] in keys and i in D)
        if len(L)<10: print(keys,len(L)); continue
        t=[]; last=-99
        for a,b in L:
            if a-last>=3: t.append((a,b)); last=a
        print(keys,len(t),'photos',round(t[0][0]),round(t[-1][0]),'signs passing the middle',crossings(t))
    J=json.load(open('/tmp/pv/probe.json')); out={}
    for d in J['drives']:
        L=sorted((a,J['signs'].get(i) or []) for i,a in d['ids']); out[d['n'],d['side'],d['day']]=crossings(L)
    pickle.dump(out,open('/tmp/cross.pkl','wb')); P=pickle.load(open('/tmp/pick.pkl','rb'))
    for k,v in out.items(): r=P[k[0]-1]; print(k,(r['name'] or '-')[:16],v[0],round(v[1],4),'map signs/3.04:',round(r['shops']['RL'.index(k[1])]))
