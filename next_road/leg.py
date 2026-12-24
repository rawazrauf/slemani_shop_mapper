import json,numpy as np,collections,pickle,glob,os
J=json.load(open('/tmp/pv/probe.json')); P=pickle.load(open('/tmp/pick.pkl','rb')); PR={(p['n'],p['side'],p['day']):p for p in json.load(open('/home/claude/slemani_shop_tools/data/probe.json'))}
SZ=J['size']; out={}
for d in J['drives']:
    n=d['n']; r=P[n-1]; H=[];per=[]; dims=collections.Counter()
    for i,a in d['ids']:
        s=SZ.get(i); dims[tuple(s) if s else None]+=1; h0=(s or [3840,2160,''])[1]; w0=(s or [3840,2160,''])[0]
        v=[((b[2]-b[0])*w0,(b[3]-b[1])*h0) for b in J['signs'].get(i) or [] if .2<(b[0]+b[2])/2<.8]; per.append(len(v)); H+=v
    H=np.array(H) if H else np.zeros((1,2)); ok=(H[:,1]>=45)&(H[:,0]>=140)
    out[n,d['side'],d['day']]=dict(med=float(np.median(H[:,1])),big=float((H[:,1]>=45).mean()),per=float(np.mean(per)),none=float(np.mean([p==0 for p in per])),nok=int(ok.sum()),n=len(d['ids']),dist=PR[n,d['side'],d['day']]['dist'],dim=[k for k,_ in dims.most_common(3) if k][:1])
    o=out[n,d['side'],d['day']]; print(n,(r['name'] or str(r['ways'][0]))[:20],d['side'],d['day'],f"dist {o['dist']:5.1f} photos {o['n']:3d} signs/photo {o['per']:.1f} none {o['none']:.0%} sign height px median {o['med']:.0f} readable(>=45px) {o['big']:.0%} n_ok/100m {o['nok']/r['len']*100:.0f}",o['dim'])
pickle.dump(out,open('/tmp/leg.pkl','wb'))
