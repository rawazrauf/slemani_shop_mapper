"""Fill empty stretches of a street picture from the iPhone drive: each photo is laid flat at the wall distance measured from its neighbour, then OpenCV finds seams and blends. Paths and stretches at the bottom are for Road 39 south (25 Dec 2026)."""
import json,cv2,numpy as np,os
G=json.load(open('shop_mapper/south/data.json')); D=G['drives'][0]['p']; F=822.
def load(k):
    for r in ('photos/','../slemani_sign_reader/photos/'):
        if os.path.exists(r+k+'.jpg'): return cv2.imread(r+k+'.jpg')
sift=cv2.SIFT_create(9000,contrastThreshold=.012); cl=cv2.createCLAHE(3,(8,8))
def feat(im,y0=.22,y1=.62):
    g=cl.apply(cv2.cvtColor(im,6)); m=np.zeros_like(g); h=g.shape[0]; m[int(y0*h):int(y1*h)]=255; q,d=sift.detectAndCompute(g,m); return np.float32([x.pt for x in q]),d/np.linalg.norm(d,axis=1,keepdims=True)
def shift(a,b,B,dr=(5.,17.)):
    (p,dp),(q,dq)=a,b; lo,hi=-F*B/dr[0],-F*B/dr[1]; S=dp@dq.T; dx=q[None,:,0]-p[:,None,0]; dy=q[None,:,1]-p[:,None,1]; S[(dx<lo)|(dx>hi)|(abs(dy)>60)]=-1
    j=S.argmax(1); s1=S[np.arange(len(p)),j]; S[np.arange(len(p)),j]=-1
    near=(np.abs(q[None,:,0]-q[j][:,None,0])<8)&(np.abs(q[None,:,1]-q[j][:,None,1])<8); S[near]=-1; s2=S.max(1); ok=(s1>.75)&(np.arccos(np.clip(s1,-1,1))<.86*np.arccos(np.clip(s2,-1,1)))
    V=(q[j]-p)[ok]; P=p[ok]
    if len(V)<5: return None
    best=max(range(len(V)),key=lambda i:(np.abs(V-V[i]).max(1)<14).sum()); I=np.abs(V-V[best]).max(1)<14; v=np.median(V[I],0); return v[0],v[1],int(I.sum()),len(V),P[I][:,1].mean()
S=cv2.imread('/tmp/w/south.png'); K=12.6; PX=70; HR=644
def fill(x0,x1,al0,al1,d0,dr,skip=(),pad=500,gam=1.0,cyo=0,keep=None):
    L=[(p[0],p[1]) for p in D if al0<=p[1]<=al1 and not any(abs(p[1]-s)<.3 for s in skip)]; I=[load(k) for k,_ in L]; Fe=[feat(i,.3,.62) for i in I]; n=len(L); W=[]; dd=[[] for _ in L]
    for i in range(n-1):
        B=L[i+1][1]-L[i][1]; r=shift(Fe[i],Fe[i+1],B,dr) if dr else None
        if r and r[2]>=5: d=-F*B/r[0]; W.append((i,r)); dd[i].append(d); dd[i+1].append(d); print('%.0f-%.0f d %.1f inl %d dy %.0f'%(L[i][1],L[i+1][1],d,r[2],r[1]))
    d=np.array([np.mean(v) if v else d0 for v in dd]); s=PX*d/F; A=[];b=[];Ay=[];by=[]
    for i in range(n): e=np.zeros(n); e[i]=.15; A.append(e); b.append(.15*(L[i][1]-K)*PX); Ay.append(e); by.append(.15*(HR+cyo))
    for i,r in W: # wall point u in i, u+dx in i+1
        e=np.zeros(n); w=min(1,r[2]/15); u=1024-r[0]/2; e[i]=w; e[i+1]=-w; A.append(e); b.append(w*((u+r[0]-1024)*s[i+1]-(u-1024)*s[i])); y=r[4]; Ay.append(e); by.append(w*((y+r[1]-768)*s[i+1]-(y-768)*s[i]))
    cx=np.linalg.lstsq(np.array(A),np.array(b),rcond=None)[0]; cy=np.linalg.lstsq(np.array(Ay),np.array(by),rcond=None)[0]; print('drift m',np.round((cx/PX+K-np.array([q[1] for q in L])),1),'y',np.round(cy-HR),'d',d.round(1))
    X0,X1=x0-pad,x1+pad; w=X1-X0; im,mk=[],[]
    for i in range(n):
        M=np.float32([[s[i],0,cx[i]-1024*s[i]-X0],[0,s[i],cy[i]-768*s[i]]]); f=I[i]
        if gam!=1: f=cv2.LUT(f,(255*(np.arange(256)/255)**gam).astype('u1'))
        im.append(cv2.warpAffine(f,M,(w,812),flags=cv2.INTER_AREA if s[i]<1 else cv2.INTER_CUBIC)); m=cv2.warpAffine(np.full(f.shape[:2],255,'u1'),M,(w,812),flags=cv2.INTER_NEAREST)
        lim=np.zeros_like(m); h=int(max(480,.75*(L[min(i+1,n-1)][1]-L[max(i-1,0)][1])*PX)); c=int(cx[i]-X0); lim[:,max(0,c-h):max(0,c+h)]=255; m&=lim; mk.append(cv2.erode(m,np.ones((3,3)),borderValue=0))
    base=S[:,X0:X1].copy(); g0,g1=x0-X0,x1-X0; bm=np.zeros((812,w),'u1'); bm[:,:g0]=255; bm[:,g1:]=255; bm[(base.astype(int).sum(2)<48)&(np.arange(812)[:,None]<300)]=0; 
    if keep: keep(bm)
    # the finished picture on both sides stays as it is, except for the last bit next to the gap
    for m in mk: m[:,:max(0,g0-pad//2)]=0; m[:,g1+pad//2:]=0
    im.append(base); mk.append(bm); cor=[(0,0)]*len(im)
    comp=cv2.detail.ExposureCompensator_createDefault(cv2.detail.ExposureCompensator_GAIN); comp.feed(cor[:n],[cv2.UMat(a) for a in im[:n]],[cv2.UMat(np.where(m>0,255,0).astype('u1')) for m in mk[:n]])
    for i in range(n): im[i]=cv2.UMat.get(comp.apply(i,(0,0),im[i],mk[i])) if isinstance(im[i],cv2.UMat) else comp.apply(i,(0,0),im[i],mk[i])
    k=.25; sm=[cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA).astype('f4') for a in im]; ms=[cv2.resize(m,(sm[0].shape[1],sm[0].shape[0]),interpolation=cv2.INTER_NEAREST) for m in mk]
    parts=[]   # (image no, x0, x1); the finished picture counts as two parts
    for t,m in enumerate(ms):
        c=np.flatnonzero(m.any(0)); 
        if not len(c): continue
        if t==n: q=np.flatnonzero(np.diff(c)>5); parts+=[(t,c[0],c[q[0]]+1),(t,c[q[0]+1],c[-1]+1)] if len(q) else [(t,c[0],c[-1]+1)]
        else: parts.append((t,c[0],c[-1]+1))
    cut=cv2.detail_GraphCutSeamFinder('COST_COLOR_GRAD').find([sm[t][:,a:b].copy() for t,a,b in parts],[(int(a),0) for t,a,b in parts],[ms[t][:,a:b].copy() for t,a,b in parts]); ms=[m*0 for m in ms]
    for (t,a,b),m in zip(parts,cut): ms[t][:,a:b]=cv2.UMat.get(m) if isinstance(m,cv2.UMat) else m
    bl=cv2.detail_MultiBandBlender(); bl.setNumBands(4); bl.prepare((0,0,w,812))
    for a,m,o in zip(im,ms,mk): m=cv2.resize(cv2.dilate(m,np.ones((3,3))),(w,812),interpolation=cv2.INTER_NEAREST)&o; bl.feed(a.astype('i2'),m,(0,0))
    r,rm=bl.blend(None,None); r=np.clip(r,0,255).astype('u1'); r[rm==0]=(17,14,13); return X0,X1,r
if __name__=='__main__':
    for n,a in (('1',dict(x0=33918,x1=38483,al0=489,al1=575,d0=7.2,dr=(6.4,8.2),gam=.8)),('2',dict(x0=94795,x1=98363,al0=1352,al1=1434,d0=6.8,dr=(5.2,8.2),gam=.8)),('3',dict(x0=84804,x1=85151,al0=1229,al1=1231,d0=13.3,dr=None,gam=.8))):
        X0,X1,r=fill(**a); cv2.imwrite(f'/tmp/w/fill{n}.png',r); np.save(f'/tmp/w/fill{n}.npy',[X0,X1]); print(n,r.shape)
    A=cv2.imread('/tmp/w/fill1.png'); B=cv2.imread('/tmp/w/fill2.png'); C=cv2.imread('/tmp/w/fill3.png'); w=2700; R=[A[:,i:i+w] for i in range(0,A.shape[1],w)]+[B[:,i:i+w] for i in range(0,B.shape[1],w)]+[C]
    cv2.imwrite('/tmp/w/fills.jpg',cv2.resize(np.vstack([np.hstack([q,np.zeros((812,w-q.shape[1],3),'u1')]) for q in R]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
