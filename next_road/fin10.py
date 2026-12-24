import pickle,numpy as np,math,json
F={o['n']:o for o in pickle.load(open('/tmp/final.pkl','rb'))}; D=pickle.load(open('/tmp/sections.pkl','rb')); road={s['i']:s for s in D['roads']}
ORDER=[2,1,4,3,5,29,14,10,32,16]
def fronts(n):
    r=F[n]['r']; s=road[r['s']]; out=[]
    for k in (0,1):
        a,b=r['a'],r['b']; O=[(max(l,a),min(h,b),d,'osm',i) for l,h,d,i in s['FO'][k] if min(h,b)-max(l,a)>.5*(h-l)]; M=[(max(l,a),min(h,b),d,'open',i) for l,h,d,i in s['FM'][k] if min(h,b)-max(l,a)>.5*(h-l)]
        ov=lambda p,q:min(p[1],q[1])-max(p[0],q[0]); M=[m for m in M if not any(ov(m,o)>.4*(m[1]-m[0]) and abs(m[2]-o[2])<15 for o in O)]
        A=O+M; A=[x for x in A if not any(y is not x and y[2]<x[2]-5 and ov(x,y)>.5*(x[1]-x[0]) for y in A)]
        out.append((sum(x[3]=='osm' for x in A),len(A)))
    return out
W=np.random.default_rng(1); T={}
for t in range(4000):
    w=W.dirichlet(np.array([.30,.25,.20,.25])*18); s={n:w@[F[n]['ph'],F[n]['bl'],F[n]['div'],F[n]['yld']] for n in F}; top=sorted(s,key=lambda n:-s[n]); 
    for q in top[:3]: T[q]=T.get(q,0)+1
    
print('in the top 3 when the weights change:',{k:f'{v/40:.0f}%' for k,v in sorted(T.items(),key=lambda x:-x[1])})
if __name__=='__main__':
    for n in ORDER: print(n,F[n]['r']['name'],'mapped front buildings / seen in open data, by side',fronts(n),'empty share',[round(1-y['front'],2) for y in F[n]['r']['side']])
