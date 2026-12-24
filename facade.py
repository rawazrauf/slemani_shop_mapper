"""Facade geometry from a COLMAP model: road line, up direction, building-front depth.
Coordinates: s = metres along the camera path, d = metres from the path towards the shops, h = metres above the camera."""
import numpy as np, pycolmap
from scipy.ndimage import median_filter, gaussian_filter1d

class Model:
    k2=0.; cx=1024.; cy=768.; PW=2048; PH=1536; low=1490      # defaults for pickles made before the dashcam support
    def __init__(M, path, gps=None, only=None, upc=None):
        r=pycolmap.Reconstruction(path); M.r=r
        I=sorted((im for im in r.images.values() if im.has_pose and (only is None or only[0]<=int(im.name[:3])<=only[1])),key=lambda im:im.name); have={im.image_id for im in I}
        M.names=[im.name for im in I]; M.idx=np.array([int(n[:3]) for n in M.names])
        M.R=np.array([im.cam_from_world().rotation.matrix() for im in I]); M.t=np.array([im.cam_from_world().translation for im in I])
        M.C=np.array([im.projection_center() for im in I])
        c=list(r.cameras.values())[0]; q=[float(x) for x in c.params]; M.f,M.cx,M.cy,M.k=q[:4]; M.k2=q[4] if len(q)>4 else 0.; M.PW,M.PH=c.width,c.height; M.low=1490 if M.PH==1536 else 1088   # last usable photo row (car edge, or the dashcam's time stamp)
        M.P=np.array([p.xyz for p in r.points3D.values() if p.error<2 and len({e.image_id for e in p.track.elements}&have)>=(3 if len(I)>4 else 2)])
        # scale from GPS (metres), median over many baselines
        M.scale=1.
        if gps is not None:
            G=np.array([gps[n[4:-4]] for n in M.names]); q=[]
            L=min(len(G)-1,max(4,min(25,len(G)//2)))
            for i in range(len(G)-L):
                if np.linalg.norm(G[i+L]-G[i])>8: q.append(np.linalg.norm(G[i+L]-G[i])/np.linalg.norm(M.C[i+L]-M.C[i]))
            M.scale=float(np.median(q)); M.scale_sd=float(np.std(q)/M.scale)
        M.C*=M.scale; M.t*=M.scale; M.P*=M.scale
        M.frame(upc)
    def frame(M,upc=None):
        # up: starts from the cameras' own up, then refined so that building fronts are vertical
        up=-(M.R[:,1,:]).mean(0); up/=np.linalg.norm(up)
        if upc is not None:                                  # a dashcam is fixed to the car: up, as the camera sees it, is the same all drive
            up=np.einsum('nji,j->ni',M.R,np.array(upc)/np.linalg.norm(upc)).mean(0); M.up=up/np.linalg.norm(up); M.lean=0; M.path(); return
        for _ in range(4):
            M.up=up; M.path(); s,d,h=M.sdh(M.P)
            ok=(d>5)&(d<40)&(h>.5)&(h<12)
            # lean of the fronts: within short stretches, slope of d against h, robustly
            sl=[]
            for a in np.arange(s.min(),s.max(),6):
                k=ok&(s>=a)&(s<a+6)
                if k.sum()<60: continue
                hh,dd=h[k],d[k]; best=(0,0)
                for m in np.linspace(-.35,.35,71):
                    e=dd-m*hh; H,_=np.histogram(e,bins=np.arange(5,41,.25)); v=np.convolve(H,[1,1],'valid').max()
                    if v>best[0]: best=(v,m)
                sl.append(best)
            m=np.average([x[1] for x in sl],weights=[x[0] for x in sl]) if sl else 0
            m=np.median(np.repeat([x[1] for x in sl],[int(x[0]) for x in sl])) if sl else 0
            n=M.nrm.mean(0); n/=np.linalg.norm(n); up=up+m*n; up/=np.linalg.norm(up); M.lean=m
        M.up=up; M.path()
    def path(M):
        up=M.up; C=M.C; e1=C[-1]-C[0]; e1-=up*(e1@up); e1/=np.linalg.norm(e1); e2=np.cross(up,e1)
        look=M.R[:,2,:].mean(0); e2*=np.sign(e2@look); M.e1,M.e2,M.o=e1,e2,C[0]
        x=(C-M.o)@e1; y=(C-M.o)@e2; z=(C-M.o)@up; o=np.argsort(x); x,y,z=x[o],y[o],z[o]
        # smooth, evenly spaced path (a car can stand still, so photos are averaged per metre first)
        X=np.arange(x[0]-25,x[-1]+25.1,.1); u=np.unique(np.round(x)); yy=np.array([np.median(y[np.round(x)==v]) for v in u]); zz=np.array([np.median(z[np.round(x)==v]) for v in u]); xx=np.array([np.mean(x[np.round(x)==v]) for v in u])
        def ext(v):
            k=min(6,len(xx)); l=np.polyfit(xx[:k],v[:k],1); r=np.polyfit(xx[-k:],v[-k:],1); q=np.interp(X,xx,v); q=np.where(X<xx[0],np.polyval(l,X),q); q=np.where(X>xx[-1],np.polyval(r,X),q); return gaussian_filter1d(q,60,mode='nearest')
        Y,Z=ext(yy),ext(zz); T=np.stack([np.gradient(X),np.gradient(Y)],1); ds=np.linalg.norm(T,axis=1); s=np.cumsum(ds)-ds[0]
        M.S=s-np.interp(x[0],X,s); M.XY=np.stack([X,Y],1); M.Z=Z; T/=ds[:,None]; M.N2=np.stack([-T[:,1],T[:,0]],1)
        M.nrm=M.N2[:,:1]*e1+M.N2[:,1:]*e2
    def sdh(M,P):
        x=(P-M.o)@M.e1; y=(P-M.o)@M.e2; z=(P-M.o)@M.up
        from scipy.spatial import cKDTree
        if not hasattr(M,'_kt') or M._kx is not M.XY: M._kt=cKDTree(M.XY); M._kx=M.XY
        # move each point to the path along the local normal (nearest path point)
        _,j=M._kt.query(np.stack([x,y],1)); v=np.stack([x,y],1)-M.XY[j]; d=(v*M.N2[j]).sum(1); return M.S[j],d,z-M.Z[j]
    def depth(M,step=.25):
        """dominant distance of the building fronts along the road, from sign height points"""
        s,d,h=M.sdh(M.P); ok=(d>6)&(d<32)&(h>-.3)&(h<9); s,d,h=s[ok],d[ok],h[ok]
        g=np.arange(M.S[0]+3,M.S[-1]-3,step); D=np.arange(6,32,.2); V=np.zeros((len(g),len(D)),'f4')
        o=np.argsort(s); s,d,h=s[o],d[o],h[o]
        for i,a in enumerate(g):
            l,r=np.searchsorted(s,[a-2.5,a+2.5])
            if r-l<8: continue
            w=np.exp(-((s[l:r]-a)/1.3)**2)*np.where(h[l:r]>.6,1.,.45); H,_=np.histogram(d[l:r],bins=np.r_[D,32]-.1,weights=w); V[i]=gaussian_filter1d(H,1.3)
        V=np.minimum(V,8)                                   # one very detailed sign must not win over a whole front
        # smooth path through the votes (Viterbi): depth may change, but costs
        n,m=V.shape; C=np.full((n,m),-1e9,'f4'); B=np.zeros((n,m),int); C[0]=V[0]; dd=np.abs(np.arange(m)[:,None]-np.arange(m)[None]); pen=np.minimum(.35*dd,3.5)
        for i in range(1,n): Q=C[i-1][None]-pen; B[i]=Q.argmax(1); C[i]=Q.max(1)+V[i]
        j=int(C[-1].argmax()); J=[j]
        for i in range(n-1,0,-1): j=B[i,j]; J.append(j)
        z=D[np.array(J[::-1])]; M.g=g; M.d_raw=z; M.dep=gaussian_filter1d(z,3); return g,M.dep
    def sweep(M,photos,use,sa,sb,q=20,dmin=4.5,dmax=17,bmax=13,reach=7,dd=.25,P1=.05,P2=.55,log=print):
        """plane-sweep stereo: depth of the front for every (s,h) cell, from how well neighbouring photos agree"""
        import cv2
        from scipy.ndimage import median_filter
        sc=M.sdh(M.C)[0]; use=sorted(use,key=lambda i:sc[i]); D=np.arange(dmin,dmax,dd); GS=5; GH=10      # cell: .25 m along, .5 m high
        h=np.arange(int(9.2*q),int(-2.4*q),-1)/q; a0=int(np.floor(sa*q/GS))*GS; n=int((sb*q-a0)//GS); nh=len(h)//GH
        V=np.zeros((nh,n,len(D)),'f4'); Wt=np.zeros((nh,n,1),'f4')+1e-3
        g={i:cv2.resize(cv2.GaussianBlur(cv2.imread(photos[i],0),(0,0),1.6),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype('f4') for i in use}
        def look(i,s,k):
            u,v,z=M.project(i,M.surf(s[::4],h[::4],const=D[k])); sz=(len(s),len(h)); f=lambda x: cv2.resize(x.astype('f4'),sz,interpolation=cv2.INTER_LINEAR)
            x,y=f(u),f(v); return cv2.remap(g[i],x/2,y/2,cv2.INTER_LINEAR),((x>4)&(x<M.PW-5)&(y>2)&(y<M.low-10)).astype('f4')
        b=lambda x: cv2.boxFilter(x,-1,(23,19))
        for c in range(len(use)-1):
            for e in (1,2):
                if c+e>=len(use): continue
                i,j=use[c],use[c+e]; m=(sc[i]+sc[j])/2; base=sc[j]-sc[i]
                if base<1 or base>bmax: continue
                l=max(int((m-reach)*q),a0); l=a0+(l-a0)//GS*GS; r=min(int((m+reach)*q),a0+n*GS); r=l+(r-l)//GS*GS
                if r-l<40: continue
                ss=np.arange(l,r)/q
                for k in range(len(D)):
                    A,ma=look(i,ss,k); B,mb=look(j,ss,k); w=ma*mb; o=b(w)+1e-3; A=A*w; B=B*w; mA,mB=b(A)/o,b(B)/o
                    va=b(A*A)/o-mA**2; vb=b(B*B)/o-mB**2; cc=(b(A*B)/o-mA*mB)/np.sqrt((va+12)*(vb+12)); cc=np.where(o>.8,np.clip(cc,-.2,1),0)
                    C=cv2.resize(cc,((r-l)//GS,nh),interpolation=cv2.INTER_AREA); V[:,(l-a0)//GS:(r-a0)//GS,k]+=C
                    if k==0: Wt[:,(l-a0)//GS:(r-a0)//GS,0]+=cv2.resize((o>.8).astype('f4'),((r-l)//GS,nh),interpolation=cv2.INTER_AREA)
        V/=np.maximum(Wt,1); V=np.maximum(V-.25,0)**1.3
        s,d,hh=M.sdh(M.P); ci=((s*q-a0)//GS).astype(int); ri=((9.2-hh)*q//GH).astype(int); ki=np.round((d-dmin)/dd).astype(int); ok=(ci>=0)&(ci<n)&(ri>=0)&(ri<nh)&(ki>=0)&(ki<len(D))
        Z=np.zeros_like(V); np.add.at(Z,(ri[ok],ci[ok],ki[ok]),.25); V+=np.minimum(gaussian_filter1d(Z,1,axis=2),.8)
        M.V=V
        M.D=D; M.ms=(a0+GS*(np.arange(n)+.5))/q; M.mh=9.2-GH*(np.arange(nh)+.5)/q
        return M.fronts()
    def fronts(M,P=9.,Ps=1.2):
        """each building = flat upper wall + flat ground floor (often set back), split at one height; clean steps between buildings"""
        V=gaussian_filter1d(M.V,1.,axis=1); D=M.D; mh=M.mh; nh,n,nd=V.shape
        B=[1.25,1.75,2.25,2.75,3.25,3.75]; up=np.stack([V[(mh>b)&(mh<8)].sum(0) for b in B]); lo=np.stack([V[(mh<=b)&(mh>-.1)].sum(0) for b in B])*1.2   # (b,n,d)
        dn=D[:,None]-D[None]                                 # lower depth minus upper depth
        ban=np.where((dn<-1.0)|(dn>5),-50,np.where(np.abs(dn)<.3,.35,0)).astype('f4')                                   # (dl,du)
        T=np.empty((n,),object); S=None; bk=np.zeros((n,len(B),nd,nd),bool); arg=np.zeros(n,int); near=[None]*n
        for c in range(n):
            col=lo[:,c][:,:,None]+up[:,c][:,None,:]+ban[None]
            if c==0: S=col; continue
            j=int(S.argmax()); arg[c]=j; jump=S.flat[j]-P; bk[c]=S>=jump; S=np.where(bk[c],S,jump)+col; S-=S.max()
        j=int(S.argmax()); st=[j]
        for c in range(n-1,0,-1):
            if not bk[c].flat[j]: j=arg[c]
            st.append(j)
        bi,li,ui=np.unravel_index(np.array(st[::-1]),(len(B),nd,nd)); M.b=np.array(B)[bi]; M.du=D[ui].copy(); M.dl=D[li].copy()
        def soft(v):                                         # small steps are the same wall: slope them; big steps stay sharp
            v=v.astype(float); e=np.r_[0,np.nonzero(np.abs(np.diff(v))>.7)[0]+1,len(v)]
            return np.concatenate([gaussian_filter1d(v[x:y],5,mode='nearest') if y-x>1 else v[x:y] for x,y in zip(e[:-1],e[1:])])
        M.du,M.dl=soft(M.du),soft(M.dl); return M.du,M.dl,M.b
    def gentle(M,sig=3.,lim=(7,14.5)):
        """one smooth wall surface through the sign level fronts"""
        w=M.V[(M.mh>1.2)&(M.mh<7)].sum(0); k=np.clip(np.round((M.du-M.D[0])/(M.D[1]-M.D[0])).astype(int),0,len(M.D)-1); w=np.minimum(w[np.arange(len(k)),k],4)+.05
        g=lambda v: gaussian_filter1d(v,sig*4,mode='nearest'); d=np.clip(M.du,*lim); M.soft=g(d*w)/g(w); return M.soft
    def surf(M,s,h,const=None):
        """world points of the picture surface: s (n,), h (m,) -> (m,n,3)"""
        X=np.interp(s,M.S,M.XY[:,0]); Y=np.interp(s,M.S,M.XY[:,1]); Z=np.interp(s,M.S,M.Z)
        Nx=np.interp(s,M.S,M.N2[:,0]); Ny=np.interp(s,M.S,M.N2[:,1])
        base=M.o+X[:,None]*M.e1+Y[:,None]*M.e2+Z[:,None]*M.up; nn=Nx[:,None]*M.e1+Ny[:,None]*M.e2
        if const is not None: d=np.full((len(h),len(s)),const)
        elif getattr(M,'soft',None) is not None: d=np.broadcast_to(np.interp(s,M.ms,M.soft),(len(h),len(s)))
        elif getattr(M,'du',None) is not None:
            c=np.clip(np.round((s-M.ms[0])/(M.ms[1]-M.ms[0])).astype(int),0,len(M.ms)-1); d=np.where(h[:,None]>M.b[c][None],M.du[c][None],M.dl[c][None])
        else: d=np.broadcast_to(np.interp(s,M.g,M.dep),(len(h),len(s)))
        return base[None]+h[:,None,None]*M.up+d[...,None]*nn[None]
    def project(M,i,W):
        q=W@M.R[i].T+M.t[i]; z=q[...,2]; x=q[...,0]/z; y=q[...,1]/z; e=np.minimum(x*x+y*y,2.2); r=1+M.k*e+M.k2*e*e
        return M.f*x*r+M.cx,M.f*y*r+M.cy,z

class Flat(Model):
    """stretch without a 3D solution (a park, open land): photos placed by GPS, camera pose copied from a solved stretch, wall at a fixed distance"""
    def __init__(M,like,names,gps,depth=13.):
        G=np.array([gps[n[4:-4]] for n in names]); M.names=names; M.idx=np.array([int(n[:3]) for n in names]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))]
        c=len(like.C)//2; e1=np.interp(0,[0],[0]); B=np.stack([like.e1,like.e2,like.up]); Rm=np.stack([r@B.T for r in like.R]); u,_,v=np.linalg.svd(Rm.mean(0)); Rm=u@v
        M.C=np.stack([s,0*s,0*s],1); M.R=np.repeat(Rm[None],len(s),0); M.t=-np.einsum('nij,nj->ni',M.R,M.C); M.f,M.k,M.k2,M.cx,M.cy,M.PW,M.PH,M.low=like.f,like.k,like.k2,like.cx,like.cy,like.PW,like.PH,like.low; M.P=np.zeros((0,3)); M.scale=1.; M.scale_sd=0.
        M.o=np.zeros(3); M.e1,M.e2,M.up=np.eye(3); M.S=np.arange(-25,s[-1]+25,.1); M.XY=np.stack([M.S,0*M.S],1); M.Z=0*M.S; M.N2=np.stack([0*M.S,0*M.S+1],1); M.nrm=M.N2[:,:1]*M.e1+M.N2[:,1:]*M.e2
        M.ms=M.S; M.soft=np.full(len(M.S),depth)
    def sweep(M,*a,**k): pass
    def gentle(M,*a): return M.soft
