import sys; sys.path.insert(0,'/tmp'); exec(open('/tmp/rect.py').read().split("if __name__")[0])
sys.path.insert(0,'/home/claude/slemani_shop_tools'); import os; os.chdir('/home/claude/slemani_shop_tools')
from check_upload import draft
up={e['tags'].get('note') for e in json.load(open('data/osm_now.json')) if e['type']=='way' and e.get('changeset')==193769269}
ST={'N':cv2.imread('strip/west3d.png'),'S':cv2.imread('strip/south3d.png')}; print({k:v.shape for k,v in ST.items()})
P=14; SW=620
def panel(sd,i,n,b,nb):
    R=D[sd]['runs'][b['k']]; s=1 if sd=='N' else -1; mid=(R['w'][b['w'][0]]+R['w'][b['w'][1]])/2; lv=b['lv'] or 2; du,dv=-1.8*lv,.5*lv*s
    im,a,(v0,v1),_=rect(sd,R['id'],P,mu=22,v0=-4 if sd=='N' else -6,v1=24); X=lambda u:int((u-a)*P); Y=lambda v:int((v1-v)*P if sd=='N' else (v-v0)*P); half=max(13,b['d']*0+abs(R['w'][b['w'][1]]-R['w'][b['w'][0]])/2+8)
    H=im.shape[0]; bar=np.full((16,im.shape[1],3),25,np.uint8)
    def tick(u,c,t): cv2.line(bar,(X(u),0),(X(u),15),c,t); cv2.line(im,(X(u),0),(X(u),10),c,t); cv2.line(im,(X(u),H-10),(X(u),H-1),c,t)
    for o in D[sd]['b']:
        if o['k']!=b['k'] or o is b: continue
        l=o['lv'] or 2
        for w in o['w']: tick(R['w'][w]-1.8*l,(90,200,90),1)
    for w in b['w']: tick(R['w'][w]+du,(255,255,0),2)
    u0,u1=sorted(R['w'][w]+du for w in b['w'])
    for v in (b['v'],b['v']+b['d']):
        y=Y(v+dv)
        for u,sg in ((u0,1),(u1,-1)): cv2.line(im,(X(u),y),(X(u)+sg*10,y),(255,255,0),2); 
    for u,sg in ((u0,1),(u1,-1)):
        for v,t in ((b['v'],1),(b['v']+b['d'],-1)): cv2.line(im,(X(u),Y(v+dv)),(X(u),Y(v+dv+t*.7)),(255,255,0),2)
    c0=max(0,X((u0+u1)/2-half)); m=np.vstack([bar,im])[:,c0:X((u0+u1)/2+half)]
    S=ST[sd]; xs=sorted(R['x'][w] for w in b['w']); pad=350; q0=int(max(0,xs[0]-pad)); st=S[:,q0:int(xs[1]+pad)].copy()
    for x in xs: cv2.line(st,(int(x-q0),0),(int(x-q0),st.shape[0]-1),(255,255,0),4)
    f=m.shape[0]/st.shape[0]; st=cv2.resize(st,(int(st.shape[1]*f),m.shape[0]),interpolation=cv2.INTER_AREA)
    # west is left in the map; the south street picture runs east to west, so flip the order only by label
    j=np.hstack([m,np.zeros((m.shape[0],6,3),np.uint8),st]); h=np.full((24,j.shape[1],3),40,np.uint8); cv2.putText(h,f"{sd}{i}-{n} {b['n']} {b['lv']}{'?' if b['q'] else ''}fl {xs[1]/70-xs[0]/70:.1f}m | {b['note'][:70]}",(4,17),0,.46,(255,255,255),1,cv2.LINE_AA); return np.vstack([h,j])
if __name__=='__main__':
    L=[]
    for side,i,n,b,_ in draft():
        if f"Road 39 {side} side, block {i}, building {n}" in up or b['osm']: continue
        L.append((side[0].upper(),i,n,b))
    L=[(sd,i,n,next(x for x in D[sd]['b'] if x['id']==b['id'])) for sd,i,n,b in L]; print(len(L)); k=0
    for z in range(0,len(L),6):
        ps=[panel(*q,None) for q in L[z:z+6]]; rows=[]
        for r in range(0,len(ps),2):
            row=np.hstack([cv2.copyMakeBorder(p,0,460-p.shape[0],0,10,cv2.BORDER_CONSTANT) for p in ps[r:r+2]]); rows.append(row)
        W=max(r.shape[1] for r in rows); cv2.imwrite(f'/tmp/y{z//6:02d}.jpg',np.vstack([cv2.copyMakeBorder(r,0,8,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]),[1,88]); print(z//6,W)
