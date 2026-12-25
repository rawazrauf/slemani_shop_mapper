exec(open('/tmp/zoomb.py').read().split("A=[big(")[0])
import math
NOW=json.load(open('data/osm_now.json')); NB={e['id']:e for e in NOW if e['type']=='node'}; mlon=111320*math.cos(math.radians(35.56))
def his(R,cs=193770871,s=1):
    ex,ey=R['e']; o=[]
    for w in NOW:
        if w['type']!='way' or 'building' not in w['tags']: continue
        P=[]
        for n in w['nodes'][:-1]:
            x=(NB[n]['lon']-R['o'][1])*mlon; y=(NB[n]['lat']-R['o'][0])*110950; P.append((ex*x+ey*y,(-ey*x+ex*y)*s))
        o.append((w,P))
    return o
def street(sd,run,u0,u1,H=520):
    R=next(r for r in D[sd]['runs'] if r['id']==run); ks=sorted(zip(R['w'],R['x'])); f=lambda u: float(np.interp(u,[k[0] for k in ks],[k[1] for k in ks])) if ks[0][0]<=u<=ks[-1][0] else (ks[0][1]+(u-ks[0][0])*70 if u<ks[0][0] else ks[-1][1]+(u-ks[-1][0])*70)
    a,b=int(f(u0)),int(f(u1)); im=ST[sd][:,a:b].copy()
    for b_ in D[sd]['b']:
        if D[sd]['runs'][b_['k']]['id']==run:
            for i in b_['w']: x=int(f(R['w'][i])-a); cv2.line(im,(x,0),(x,im.shape[0]),(255,255,0),5)
    for w,P in his(R):
        us=sorted(p[0] for p in P); vm=sum(p[1] for p in P)/4
        if w['changeset']!=193770871 or abs(vm-8.5)>4: continue
        l=(us[0]+us[1])/2; r=(us[-1]+us[-2])/2
        for q in (l,r): x=int(f(q)-a); cv2.line(im,(x,430),(x,im.shape[0]),(80,80,255),6)
        cv2.putText(im,f"{w['tags'].get('building:colour','-')} {w['tags'].get('building:levels','-')}",(int(f(l)-a)+8,im.shape[0]-20),0,1.0,(80,80,255),3,cv2.LINE_AA)
    k=H/im.shape[0]; return cv2.resize(im,(int(im.shape[1]*k),H),interpolation=cv2.INTER_AREA)
def sat(sd,run,u0,u1,P=22,v0=-4,v1=22,fl=3):
    im,a,_,R=rect(sd,run,P,mu=30,v0=v0,v1=v1); X=lambda u:int((u-a)*P); Y=lambda v:int((v1-v)*P); g=im.copy()
    for b in D[sd]['b']:
        if D[sd]['runs'][b['k']]['id']==run:
            n=b['lv'] or 2
            for i in b['w']: cv2.line(g,(X(R['w'][i]-1.8*n),0),(X(R['w'][i]-1.8*n),40),(255,255,0),4)
    for w,p in his(R):
        if w['changeset']!=193770871: continue
        n=int(w['tags'].get('building:levels',3)); c=sorted(p,key=lambda q:math.atan2(q[1]-8,q[0]-sum(z[0] for z in p)/4)); cv2.polylines(g,[np.array([[X(q[0]-1.8*n),Y(q[1]+.5*n)] for q in c])],True,(80,80,255),2,cv2.LINE_AA)
    return np.vstack([im[:,X(u0):X(u1)],np.zeros((8,X(u1)-X(u0),3),np.uint8),g[:,X(u0):X(u1)]])
for j,(u0,u1) in enumerate(((-50,-2),(-12,36),(28,78))):
    a=street('N','n3',u0,u1); b=sat('N','n3',u0-5.4,u1-5.4); w=max(a.shape[1],b.shape[1]); cv2.imwrite(f'/tmp/h{j}.jpg',np.vstack([cv2.resize(a,(2300,int(a.shape[0]*2300/a.shape[1]))),cv2.resize(b,(2300,int(b.shape[0]*2300/b.shape[1])))]),[1,85]); print(a.shape,b.shape)
