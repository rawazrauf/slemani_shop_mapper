"""Project photos onto the building-front surface (facade.py), then stitch with OpenCV's stitching engine:
block gain exposure compensation -> graph-cut seams -> multi-band blending (same parts OpenStitching uses)."""
import cv2, numpy as np, time
PX=70; H0,H1=-2.4,9.2                       # pixels per metre; metres below / above the camera
def warp(M,i,photo,sa,sb):
    s=np.arange(sa,sb)/PX; h=np.arange(int(H1*PX),int(H0*PX),-1)/PX
    u,v,z=M.project(i,M.surf(s,h)); mx=u.astype('f4'); my=v.astype('f4')
    im=cv2.remap(photo,mx,my,cv2.INTER_AREA if False else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    m=((mx>6)&(mx<M.PW-7)&(my>4)&(my<M.low)).astype('u1')*255      # bottom rows hold the car's own dashboard edge
    return im,m
def stitch(M,photos,use,sa,sb,ex=1.5,cap=11.,seam=.5,log=print):
    """use: list of model photo numbers; sa,sb: metres. returns image, owner map (photo number per pixel)"""
    t=time.time(); sc,_,_=M.sdh(M.C); use=sorted(use,key=lambda i:sc[i]); a0=int(sa*PX); W=int(sb*PX)-a0; Hh=int(H1*PX)-int(H0*PX)
    I,K,X=[],[],[]
    for n,i in enumerate(use):
        l=sc[use[n-1]]-ex if n else sc[i]-cap; r=sc[use[n+1]]+ex if n+1<len(use) else sc[i]+cap
        l=max(l,sc[i]-cap,sa); r=min(r,sc[i]+cap,sb)
        if r-l<1: continue
        im,m=warp(M,i,cv2.imread(photos[i]),int(l*PX),int(r*PX)); I.append(im); K.append(m); X.append((int(l*PX)-a0,0,i))
    log(len(I),'warped',round(time.time()-t))
    co=[(x,0) for x,_,_ in X]; D=cv2.detail
    small=[cv2.resize(i,None,fx=seam,fy=seam,interpolation=cv2.INTER_AREA) for i in I]; sm=[cv2.resize(k,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_NEAREST) for k,s in zip(K,small)]; sco=[(int(round(x*seam)),0) for x,_ in co]
    comp=D.BlocksChannelsCompensator(32,32,1) if False else D.ExposureCompensator_createDefault(D.EXPOSURE_COMPENSATOR_GAIN_BLOCKS)
    comp.feed(corners=sco,images=[cv2.UMat(s) for s in small],masks=[(cv2.UMat(m),255) for m in sm]) if False else comp.feed(sco,small,sm)
    small=[comp.apply(n,sco[n],s,sm[n]) for n,s in enumerate(small)]
    fm=D.GraphCutSeamFinder('COST_COLOR_GRAD').find([s.astype('f4')+0 for n,s in enumerate(small)],sco,[m.copy() for m in sm]); fm=[f.get() if isinstance(f,cv2.UMat) else f for f in fm]
    log('seams',round(time.time()-t))
    bl=D.MultiBandBlender(0,4); bl.prepare((0,0,W,Hh)); own=np.full((Hh//4,W//4),-1,'i2')
    for n,(im,k) in enumerate(zip(I,K)):
        im=comp.apply(n,co[n],im,k); f=cv2.resize(cv2.dilate(fm[n],None),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR); f=((f>127)&(k>0)).astype('u1')*255
        bl.feed(cv2.UMat(im.astype('i2')),f,co[n])
        o=cv2.resize(f,(im.shape[1]//4,im.shape[0]//4),interpolation=cv2.INTER_NEAREST); x=co[n][0]//4; o=o[:own.shape[0],:own.shape[1]-x]; own[:o.shape[0],x:x+o.shape[1]][o>0]=X[n][2]
    r,m=bl.blend(None,None); r=np.clip(r,0,255).astype('u1'); log('blended',round(time.time()-t),r.shape); return r,own

def busy(im,q):
    """0..1: how much a spot looks like lettering (dense upright strokes; wires are flat lines, so they do not count)"""
    g=cv2.cvtColor(np.clip(im,0,255).astype('u1'),cv2.COLOR_BGR2GRAY).astype('f4'); dx=np.minimum(np.abs(cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3))/4,40)
    t=cv2.boxFilter(dx,-1,(int(q*.9)|1,int(q*.35)|1)); return np.clip((t-3.5)/7,0,1)

def choose(M,photos,use,sa,sb,text={},q=16,cap=10.5,A=1.0,B=.16,C=.9,fix=5.,bad={},T=150.,flex=1.5):
    """which photo to show where (after Agarwala et al. 2006, along the road): every photo may cover any stretch; pay for looking
    sideways, for things only that photo has (passing cars) and for every change of photo where the two photos disagree"""
    sc=M.sdh(M.C)[0]; use=sorted(use,key=lambda i:sc[i]); n=int((sb-sa)*4); h=np.arange(int(9*q),int(-2.4*q),-1)/q; a0=int(sa*q); W=int(sb*q)-a0; k4=q//4; n=W//k4
    wt=np.where(h>7.5,.5,np.where(h>.2,1.,.35))[:,None].astype('f4'); wt/=wt.sum()
    I={}; TX={}; DI={}; TC={}
    for i in use:
        l=max(a0,int((sc[i]-cap)*q)); r=min(a0+W,int((sc[i]+cap)*q)); l=a0+(l-a0+k4-1)//k4*k4; r=a0+(r-a0)//k4*k4
        if r-l<q: continue
        u,v,z=M.project(i,M.surf(np.arange(l,r)/q,h)); g=cv2.resize(cv2.GaussianBlur(cv2.imread(photos[i]),(0,0),2.2),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
        im=cv2.remap(g,(u/4).astype('f4'),(v/4).astype('f4'),cv2.INTER_LINEAR).astype('f4'); m=((u>8)&(u<M.PW-9)&(v>4)&(v<M.low)).astype('f4')
        gain=float((im.mean(2)*m)[h<8].sum()/max(1,m[h<8].sum())); im=im*(105/max(gain,40)); I[i]=(l-a0,im,m); TX[i]=.25*busy(im,q)
        tm=np.zeros((M.PH//4,M.PW//4),'u1')                          # sign lettering found by the text detector, with a margin
        for b in text.get(i,[]): cv2.fillPoly(tm,[np.round(np.array(b)/4).astype(int)],255); cv2.polylines(tm,[np.round(np.array(b)/4).astype(int)],True,255,7)
        t0=np.zeros((M.PH//4,M.PW//4),'u1'); [cv2.fillPoly(t0,[np.round(np.array(b)/4).astype(int)],255) for b in text.get(i,[])]; TC[i]=((cv2.remap(t0,(u/4).astype('f4'),(v/4).astype('f4'),cv2.INTER_LINEAR)/255.*(h[:,None]>1))*wt).sum(0)
        tm=cv2.morphologyEx(tm,cv2.MORPH_CLOSE,np.ones((3,23),'u1')); TX[i]=np.maximum(TX[i],cv2.remap(tm,(u/4).astype('f4'),(v/4).astype('f4'),cv2.INTER_LINEAR).astype('f4')/255)
    use=[i for i in use if i in I]; L=len(use); U=np.full((L,n),1e6,'f4')
    best=np.zeros(W,'f4')                                   # how much lettering is legible at each place, in the photo that shows it best
    for i in use: l=I[i][0]; w=len(TC[i]); TC[i]=cv2.blur(TC[i].astype('f4').reshape(1,-1),(q,1)).ravel(); best[l:l+w]=np.maximum(best[l:l+w],TC[i])
    # consensus image: per pixel median of the photos that see it
    for a,i in enumerate(use):
        l,im,m=I[i]; w=im.shape[1]; st=[im]; ms=[m]
        for j in use[max(0,a-3):a+4]:
            if j==i: continue
            l2,i2,m2=I[j]; o0,o1=max(l,l2),min(l+w,l2+i2.shape[1])
            if o1-o0<q: continue
            t=np.full_like(im,np.nan); t[:,o0-l:o1-l]=np.where(m2[:,o0-l2:o1-l2,None]>0,i2[:,o0-l2:o1-l2],np.nan); st.append(t)
        im2=np.where(m[...,None]>0,im,np.nan); st[0]=im2
        import warnings; warnings.simplefilter('ignore'); md=np.nanmedian(np.stack(st),0) if len(st)>2 else im
        e=np.minimum(np.nan_to_num(np.abs(im-md).mean(2)),70); e=cv2.boxFilter(e,-1,(q//2+1,q//2+1)); DI[i]=(sa+l/q if False else (l+a0)/q,e)
        dis=(e*wt).sum(0); miss=((1-m)*wt).sum(0); s=(np.arange(w)+l+a0)/q; ob=np.abs(s-sc[i])/cap
        c=A*ob**2*2+B*np.maximum(dis-6,0)+np.maximum(miss-.12,0)*90+miss*8+14*(best[l:l+w]-TC[i])+bad.get(int(M.idx[i]),0); U[a,l//k4:(l+w)//k4]=c.reshape(-1,k4).mean(1)
    # cost of changing photo at each place
    SW={}
    for a in range(L):
        for b in range(a+1,min(L,a+5)):
            l,im,m=I[use[a]]; l2,i2,m2=I[use[b]]; o0,o1=max(l,l2),min(l+im.shape[1],l2+i2.shape[1])
            if o1-o0<2*q: continue
            x=im[:,o0-l:o1-l]; y=i2[:,o0-l2:o1-l2]; mm=m[:,o0-l:o1-l]*m2[:,o0-l2:o1-l2]
            sob=lambda z: np.stack([cv2.Sobel(z,cv2.CV_32F,1,0),cv2.Sobel(z,cv2.CV_32F,0,1)],-1).reshape(z.shape[0],z.shape[1],-1)
            e=np.abs(x-y).mean(2)+.25*np.abs(sob(x)-sob(y)).mean(2); e=np.where(mm>0,e,np.where((m[:,o0-l:o1-l]+m2[:,o0-l2:o1-l2])>0,8,30)); e=np.maximum(e-5,0)+T*np.maximum(TX[use[a]][:,o0-l:o1-l],TX[use[b]][:,o0-l2:o1-l2])
            # best seam that stays within half a metre of the place: dynamic programming would allow slopes; a sliding minimum over 3 px steps is close
            r=int(q*flex); p=cv2.erode(cv2.boxFilter(e,-1,(1,5)),np.ones((1,2*r+1)))*.6+cv2.erode(e,np.ones((1,5)))*.4
            c=(p*wt).sum(0); c=c.reshape(-1,k4).mean(1); f=np.full(n,1e6,'f4'); e4=q//k4; f[o0//k4+e4:o1//k4-e4]=c[e4:len(c)-e4]; SW[a,b]=f*C+fix
    S=np.full((L,n),1e9); P=np.full((L,n),-1,int); S[:,0]=U[:,0]*.25
    for c in range(1,n):
        S[:,c]=S[:,c-1]; P[:,c]=np.arange(L)
        for b in range(L):
            for a in range(max(0,b-4),b):
                if (a,b) in SW:
                    v=S[a,c-1]+SW[a,b][c]
                    if v<S[b,c]: S[b,c]=v; P[b,c]=a
        S[:,c]+=U[:,c]*.25
    j=int(S[:,-1].argmin()); seq=[j]
    for c in range(n-1,0,-1): j=P[j,c]; seq.append(j)
    seq=np.array(seq[::-1]); cut=np.nonzero(np.diff(seq))[0]+1; b=[0,*cut,n]
    M.DI=DI; M.q=q; M.LI=I; M.LT=TX; M.a0=a0; return [(use[seq[x]],sa+x/4,sa+y/4) for x,y in zip(b[:-1],b[1:])]

def seams(M,plan,pad=3.5,T=160.,u=.08,base=1.5):
    """exact graph cut between each pair of neighbouring photos (max-flow, PyMaxflow). Energy as in Agarwala et al.: colour difference
    along the cut + staying off lettering + preferring the photo that shows what most photos show (no pole or passing car in front)"""
    import maxflow
    q=M.q; A=M.a0; Hh=next(iter(M.LI.values()))[1].shape[0]; h=9-np.arange(Hh)/q; rw=np.where(h>.3,1.,.3)[:,None]; out=[]
    for (i,l,c),(j,_,r) in zip(plan[:-1],plan[1:]):
        w0=c-min(pad,(c-l)/2); w1=c+min(pad,(r-c)/2); (li,Ii,mi),(lj,Ij,mj)=M.LI[i],M.LI[j]
        x0=max(int(w0*q)-A,li,lj); x1=min(int(w1*q)-A,li+Ii.shape[1],lj+Ij.shape[1]); f=lambda Z,l0: Z[:,x0-l0:x1-l0]
        x,y=f(Ii,li),f(Ij,lj); ma,mb=f(mi,li),f(mj,lj); dx=lambda z: cv2.Sobel(z,cv2.CV_32F,1,0)
        e=np.abs(x-y).mean(2)+.25*np.abs(dx(x)-dx(y)).mean(2); e=np.maximum(e-4,0)*rw**.5+T*np.maximum(f(M.LT[i],li),f(M.LT[j],lj))*np.where(h[:,None]>.2,1,.4)+base
        da,db=f(M.DI[i][1],li),f(M.DI[j][1],lj); m=np.minimum(da,db); ua=u*np.maximum(da-m-5,0)*rw+300*(ma==0); ub=u*np.maximum(db-m-5,0)*rw+300*(mb==0)
        ua[:,-8:]=1e5; ub[:,:8]=1e5; g=maxflow.Graph[float](); n=g.add_grid_nodes(e.shape); eh=np.zeros_like(e); eh[:,:-1]=(e[:,:-1]+e[:,1:])/2; ev=np.zeros_like(e); ev[:-1]=(e[:-1]+e[1:])/2
        g.add_grid_edges(n,eh,np.array([[0,0,0],[0,0,1],[0,0,0]]),symmetric=True); g.add_grid_edges(n,ev,np.array([[0,0,0],[0,0,0],[0,1,0]]),symmetric=True)
        g.add_grid_tedges(n,ub,ua); g.maxflow(); lab=g.get_grid_segments(n); lab[:,:7]=False; lab[:,-7:]=True          # True = second photo
        out.append(((x0+A)/q,(x1+A)/q,lab.astype('f4')))
    return out

def compose(M,photos,plan):
    """full size: photos cut along the graph-cut seams, exposure matched and blended by OpenCV's stitching engine"""
    a0=int(plan[0][1]*PX); W=int(plan[-1][2]*PX)-a0; Hh=int(H1*PX)-int(H0*PX); q=M.q; cuts=seams(M,plan); I,K,F,co=[],[],[],[]; Y=((H1-9)*0+np.arange(Hh)/PX-(H1-9))*q
    for n,(i,l,r) in enumerate(plan):
        l2=cuts[n-1][0] if n else l; r2=cuts[n][1] if n<len(plan)-1 else r; xa,xb=int(l2*PX),int(r2*PX); im,m=warp(M,i,cv2.imread(photos[i]),xa,xb); f=np.ones(m.shape,'f4')
        X=np.arange(xa,xb)/PX
        for c,first in ((cuts[n-1] if n else None,False),(cuts[n] if n<len(plan)-1 else None,True)):
            if c is None: continue
            A,B=np.meshgrid(np.clip((X-c[0])*q-.5,0,c[2].shape[1]-1.01).astype('f4'),np.clip(Y,0,c[2].shape[0]-1.01).astype('f4')); z=cv2.remap(cv2.GaussianBlur(c[2],(0,0),1.),A,B,cv2.INTER_LINEAR); f*=(z<=.5) if first else (z>.5)
        I.append(im); K.append(m); F.append(f); co.append((xa-a0,0))
    D=cv2.detail; k=.25; GAIN=D.EXPOSURE_COMPENSATOR_GAIN; small=[cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) for i in I]; sm=[cv2.resize(m,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_NEAREST) for m,s in zip(K,small)]
    comp=D.ExposureCompensator_createDefault(GAIN); comp.feed([(int(round(x*k)),0) for x,_ in co],small,sm)
    bl=D.MultiBandBlender(0,4); bl.prepare((0,0,W,Hh)); own=np.full((Hh//4+1,W//4+1),-1,'i2')
    for n,(im,m) in enumerate(zip(I,K)):
        im=comp.apply(n,co[n],im,m); f=((F[n]>0)&(m>0)).astype('u1')*255; bl.feed(cv2.UMat(im.astype('i2')),f,co[n])
        o=f[::4,::4]; x=co[n][0]//4; o=o[:own.shape[0],:own.shape[1]-x]; own[:o.shape[0],x:x+o.shape[1]][o>0]=plan[n][0]
    r,m=bl.blend(None,None); r=np.clip(r,0,255).astype('u1'); m=m.get() if isinstance(m,cv2.UMat) else m; r[m==0]=(17,14,13); return r,own
