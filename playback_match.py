"""python3 playback_match.py <north|south> <play keys> <every nth photo> <photo folder>: finds playback photos on the street picture (SuperPoint + LightGlue, then an affine fit) and saves
{photo id: [strip x of the picture's middle, matching points]} in data/playback_places_<side>.json. playback.py then moves each drive to fit; run playback.py, this, and playback.py again.
Needs torch, lightglue, and strip/*.png. For a stretch with no GPS fix, use step 1 and add "time" to that part in data/playback_<road>.json."""
import json,sys,time,cv2,numpy as np,torch; torch.set_num_threads(2); torch.set_grad_enabled(False)
from lightglue import LightGlue,SuperPoint
from lightglue.utils import rbd
side, keys, every, SRC = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), sys.argv[4]; base='shop_mapper/'+('south/' if side=='south' else ''); K=.45
S=cv2.imread('strip/'+('south3d' if side=='south' else 'west3d')+'.png',0); S=cv2.resize(S,None,fx=K,fy=K,interpolation=cv2.INTER_AREA); cl=cv2.createCLAHE(2,(8,8))
ex=SuperPoint(max_num_keypoints=900).eval(); lg=LightGlue(features='superpoint',depth_confidence=.9,width_confidence=.95).eval()
T=lambda g: torch.from_numpy(cl.apply(g)[None,None].astype('f4')/255)
t=time.time(); KP,DS=[],[]
for a in range(0,S.shape[1],1000):
    c=S[:,max(0,a-16):a+1016]
    if c.std()<3 or c.shape[1]<64: continue
    f=rbd(ex.extract(T(c),resize=None)); k=f['keypoints']; k[:,0]+=max(0,a-16); m=(k[:,0]>=a)&(k[:,0]<a+1000); KP.append(k[m]); DS.append(f['descriptors'][m])
KP=torch.cat(KP); DS=torch.cat(DS); print('strip points',len(KP),round(time.time()-t),flush=True)
D=json.load(open(base+'play/play.json')); fn=f'data/playback_places_{side}.json'
try: out=json.load(open(fn))
except Exception: out={}
for P in D['plays']:
    if P['k'] not in keys: continue
    ok=n=0; R=P['f']; last=0.
    for i in range(0,len(R),every):
        r=R[i]
        if r[0] in out: continue
        n+=1; g=cv2.imread(f"{SRC}/{r[0]}.jpg",0); g=cv2.resize(g,(768,432),interpolation=cv2.INTER_AREA)
        f=ex.extract(T(g),resize=None); W=3200*K if abs(last)<1500 else 5500*K; cx=(r[2]+last)*K; m=(KP[:,0]>cx-W)&(KP[:,0]<cx+W); k=KP[m]
        if len(k)<60: continue
        if len(k)>2600: q=torch.randperm(len(k))[:2600]; k=k[q]; d=DS[m][q]
        else: d=DS[m]
        o=k.clone(); o[:,0]-=float(k[:,0].min()); M=lg({'image0':f,'image1':{'keypoints':o[None],'descriptors':d[None],'image_size':torch.tensor([[float(o[:,0].max())+1,S.shape[0]]])}}); mt=rbd(M)['matches'].numpy()
        if len(mt)<12: continue
        a=f['keypoints'][0].numpy()[mt[:,0]]; b=k.numpy()[mt[:,1]]; A,inl=cv2.estimateAffine2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=14,maxIters=4000)
        if A is None or inl.sum()<12 or not .5<A[0,0]<2.2 or abs(A[1,0])>.45: continue
        x=float((A@[384,216,1])[0])/K; last=.5*last+.5*(x-r[2]); out[r[0]]=[round(x),int(inl.sum())]; ok+=1
    print(P['k'],'tried',n,'placed',ok,round(time.time()-t),flush=True); json.dump(out,open(fn,'w'))
