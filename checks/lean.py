import sys; sys.path.insert(0,'/tmp')
from rect import *
from scipy.ndimage import gaussian_filter
G={}
for sd in 'NS':
    for R in D[sd]['runs']:
        im,a,(v0,v1),_=rect(sd,R['id'],PX=5,mu=16,v0=-10,v1=30); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float); ok=(im.sum(2)>0); g=gaussian_filter(np.minimum(g,235),1.0)
        gu=np.abs(np.gradient(g,axis=1)); gv=np.abs(np.gradient(g,axis=0)); bad=~ok; bad=cv2.dilate(bad.astype(np.uint8),np.ones((9,9)))>0; gu[bad]=np.nan; gv[bad]=np.nan
        gu/=np.nanmean(gu); gv/=np.nanmean(gv); G[R['id']]=(gu,gv,a,v0,v1,sd)
def line(M,run,p,q):
    gu,gv,a,v0,v1,sd=G[run]; H,W=gu.shape; t=np.linspace(.08,.92,30); u=p[0]+t*(q[0]-p[0]); v=p[1]+t*(q[1]-p[1]); j=((u-a)*5).round().astype(int); i=((v1-v)*5 if sd=='N' else (v-v0)*5).round().astype(int); k=(i>=0)&(i<H)&(j>=0)&(j<W)
    if k.sum()<12: return np.nan
    x=M[i[k],j[k]]; return np.nanmean(x) if np.isfinite(x).sum()>8 else np.nan
B=[(sd,D[sd]['runs'][b['k']],b) for sd in 'NS' for b in D[sd]['b'] if b['lv'] and 'house' not in b['t'] and b['t']!='construction']
def score(lu,lv,walls=True,ends=True,runs=None):
    A=[];C=[]
    for sd,R,b in B:
        if runs and R['id'] not in runs: continue
        n=float(b['lv']); s=1 if sd=='N' else -1; du,dv=lu*n,lv*n*s; w0,w1=R['w'][b['w'][0]]+du,R['w'][b['w'][1]]+du; f,e=b['v']+dv,b['v']+b['d']+dv; gu,gv=G[R['id']][:2]
        A+= [line(gu,R['id'],(w0,f+1),(w0,e-1)),line(gu,R['id'],(w1,f+1),(w1,e-1))]; C+=[line(gv,R['id'],(w0,f),(w1,f)),line(gv,R['id'],(w0,e),(w1,e))]
    return np.nanmean(A),np.nanmean(C)
print('walls: score by lean along the road per floor'); 
for lu in np.arange(-3.2,1.61,.2): print(round(lu,1),round(score(lu,.6)[0],3),end=' | ')
print('\nfronts and backs: by lean north per floor')
for lv in np.arange(-1.2,2.41,.2): print(round(lv,1),round(score(-1.8,lv)[1],3),end=' | ')
print()
for sd in 'NS':
    ids=[R['id'] for R in D[sd]['runs']]; print(sd,'walls',[(round(lu,1),round(score(lu,.6,runs=ids)[0],3)) for lu in np.arange(-2.8,.21,.4)],'\n  v',[(round(lv,1),round(score(-1.8,lv,runs=ids)[1],3)) for lv in np.arange(-1.2,2.41,.4)])
