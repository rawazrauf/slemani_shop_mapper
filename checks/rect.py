import json,math,cv2,numpy as np,glob,os,sys
KX,KY=111320*math.cos(math.radians(35.56)),110950
F=sorted((f for f in glob.glob('/tmp/claude-tool-results/*/mcp-remote-browser-blob-17981766*.png')),key=lambda f:(int(f.split('blob-')[1].split('-')[0]),os.path.getmtime(f)))
V=json.load(open('/tmp/views.json'))
FF=[f for f in F if '1798176623' not in f]; 
# order inside one batch: by the number in the list the tool gave
ORDER=['f3ogb1','sjxwsv','cqy37s','nb9eps','2814f1','r1atyy','iaeowl','exv715','4m5k1b','9z9m53','904pev']
IM=[cv2.imread(next(f for f in FF if o in f)) for o in ORDER]; K=1306/1330
merc=lambda lon,lat:(( lon+180)/360*256*2**20,(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*256*2**20)
D={'N':json.load(open('/home/claude/slemani_shop_mapper/buildings.json')),'S':json.load(open('/home/claude/slemani_shop_mapper/south/buildings.json'))}
def rect(sd,run,PX=10,mu=12,v0=-14,v1=30):
    R=next(r for r in D[sd]['runs'] if r['id']==run); s=1 if sd=='N' else -1; ex,ey=R['e']; us=[w for w in R['w']]; a,b=min(us)-mu,max(us)+mu
    W,H=int((b-a)*PX),int((v1-v0)*PX); jj,ii=np.meshgrid(np.arange(W),np.arange(H)); u=a+(jj+.5)/PX; v=(v1-(ii+.5)/PX) if sd=='N' else (v0+(ii+.5)/PX)
    x=ex*u-ey*v*s; y=ey*u+ex*v*s; lon=R['o'][1]+x/KX; lat=R['o'][0]+y/KY; mx,my=merc(lon,lat); out=np.zeros((H,W,3),np.uint8); best=np.full((H,W),1e9)
    for im,(q,la,lo) in zip(IM,V):
        cx,cy=merc(lo,la); px=652.5+(mx-cx)*K; py=461+(my-cy)*K; ok=(px>2)&(px<1303)&(py>72)&(py<888)&~((px>1264)&(py>140)&(py<508))&~((px<200)&(py>862)); d=np.abs(px-652)+ .6*np.abs(py-470)
        w=ok&(d<best); t=cv2.remap(im,px.astype(np.float32),py.astype(np.float32),cv2.INTER_CUBIC); out[w]=t[w]; best[w]=d[w]
    return out,a,(v0,v1),R
def draw(sd,run,PX=10,drafts=True,new=None,**k):
    im,a,(v0,v1),R=rect(sd,run,PX,**k); H,W=im.shape[:2]; X=lambda u:int((u-a)*PX); Y=lambda v:int((v1-v)*PX if sd=='N' else (v-v0)*PX)
    top=np.full((46,W,3),30,np.uint8); 
    for u in range(int(math.ceil(a/5)*5),int(a+W/PX)+1,5):
        cv2.line(top,(X(u),30),(X(u),46),(255,255,255),1); cv2.putText(top,str(u),(X(u)-12,24),0,.5,(255,255,255),1,cv2.LINE_AA)
        cv2.line(im,(X(u),0),(X(u),H-1),(200,200,200),1) if False else None
    for v in range(-10,int(v1)+1,5):
        cv2.line(im,(0,Y(v)),(14,Y(v)),(0,255,255),1); cv2.putText(im,str(v),(17,Y(v)+5),0,.45,(0,255,255),1,cv2.LINE_AA); cv2.line(im,(W-14,Y(v)),(W-1,Y(v)),(0,255,255),1)
    if drafts:
        for b in D[sd]['b']:
            if D[sd]['runs'][b['k']]['id']!=run: continue
            u0,u1=R['w'][b['w'][0]],R['w'][b['w'][1]]; cv2.rectangle(im,(X(u0),Y(b['v'])),(X(u1),Y(b['v']+b['d'])),(255,0,255),1); 
            yy=Y(-5) ; cv2.putText(im,b['n'][:11],(X(min(u0,u1))+2,yy+(14 if b['w'][0]%2 else 0)),0,.42,(255,160,255),1,cv2.LINE_AA)
    if new:
        for n in new: P=np.array([[X(u),Y(v)] for u,v in n]); cv2.polylines(im,[P],True,(60,255,60),2,cv2.LINE_AA)
    return np.vstack([top,im])
if __name__=='__main__':
    for sd in 'NS':
        for R in D[sd]['runs']: im=draw(sd,R['id']); cv2.imwrite(f"/tmp/r_{R['id']}.png",im); print(R['id'],im.shape,[round(w,1) for w in R['w']])
