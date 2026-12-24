"""Carry positions from the old strip (stitch.py, 1100 px photos) to a facade_strip.py strip, through the photo each one was marked on."""
import json,os,pickle,sys,numpy as np, ortho
class Conv:
    def __init__(c,old,new,img):
        c.F=json.load(open(f'strip/{old}.json'))['frames']; c.L=pickle.load(open(f'strip/{new}.pkl','rb')); c.U=json.load(open(f'strip/{new}.json')); nm={n[4:-4]:int(n[:3]) for n in os.listdir(img)}
        c.F=[dict(f,i=nm[f['id']]) for f in c.F if f['id'] in nm]
    def px(c,P,s,h): return c.U['w']-1-(P['U']+(s-P['sa'])*ortho.PX), (ortho.H1-h)*ortho.PX
    def photo(c,i,u,v,street=False):
        """photo number and pixel (2048 wide) -> strip x,y"""
        for P in c.L:
            M=P['M']; k=np.nonzero(M.idx==i)[0]
            if not len(k): continue
            k=int(k[0]); s=np.arange(M.sc[k]-12,M.sc[k]+12,.05); h=np.arange(-2.4,9.2,.05) if not street else np.array([0.]); U,V,z=M.project(k,M.surf(s,h)); e=np.abs(U-u)+(np.abs(V-v) if not street else 0)+1e4*(z<=0); a,b=np.unravel_index(e.argmin(),e.shape)
            if P['sa']-.6<=s[b]<=P['sb']+.6 and e[a,b]<60: x,y=c.px(P,s[b],h[a]); return x,y,float(e[a,b])
    def old(c,x,y,street=False):
        for f in sorted(c.F,key=lambda f:abs(f['x']+550-x))[:7]:
            r=c.photo(f['i'],(x-f['x'])*2048/1100,y*2048/1100,street)
            if r: return round(r[0]),round(r[1]),f['i'],abs(f['x']+550-x)
if __name__=='__main__':
    c=Conv('westbound','west3d','/tmp/sfm/img'); sys.path.insert(0,'walk'); import road39_north as W
    out={'S':{},'STREETS':[],'CUT':[]}; far=[]
    for s in W.S:
        r=c.old(s[4],s[5]); 
        if r is None or r[3]>560: far.append((s[0],s[1],s[4],r))
        if r: out['S'][s[0]]=r[:2]
    for n in ('STREETS','CUT'):
        for a,x,t in getattr(W,n): r=c.old(x,300,True); out[n].append([a,r[0] if r else None,t]); 
    print('unsure:',far); st=[q for q in out['STREETS'] if q[1]]; A=np.array([q[0] for q in st]); X=np.array([q[1] for q in st])/ortho.PX; k=np.median(A-X); print('streets: metres off a plain ruler',[(q[2],round(float(a-x-k),1)) for q,a,x in zip(st,A,X)]); print('CUT',out['CUT'])
    json.dump(out,open('/tmp/w/conv.json','w'))
