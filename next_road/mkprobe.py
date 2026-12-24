import pickle,numpy as np,datetime as dt,collections,json,sys
P=pickle.load(open('/tmp/pick.pkl','rb')); D=pickle.load(open('/tmp/sections.pkl','rb')); road={s['i']:s for s in D['roads']}; SI=D['SIDE']; SQ=D['SQ']
IDX=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,16,18,19,21,22,24,25,26,29,31,32,36,37,38,40,41,44,45]
day=lambda t: dt.datetime.fromtimestamp(t/1000,dt.UTC).date(); out=[]
for n in IDX:
    r=P[n-1]; s=road[r['s']]
    for k in (0,1):
        a,t,q,sq,dist,ix=s['PHS'][k]; g=collections.defaultdict(list)
        for j in np.nonzero((a>=r['a']-3)&(a<=r['b']+3))[0]: g[day(t[j])].append(j)
        bins=np.arange(r['a']+2.5,r['b'],5); C=[]
        for d,v in g.items():
            v=np.array(v); z=np.sort(a[v])
            if len(z)<12: continue
            j=np.clip(np.searchsorted(z,bins),1,len(z)-1); c=(np.minimum(abs(z[j]-bins),abs(z[j-1]-bins))<=6).mean()
            if c>=.85: C.append((d,float(c),float(np.median(dist[v])),v))
        C.sort(key=lambda c:c[0]); 
        if not C: print(n,k,'none'); continue
        ch=[C[-1]]; close=min((c for c in C if str(c[0])>='2026-06'),key=lambda c:c[2],default=C[-1])
        if close[2]<ch[0][2]-4: ch.append(close)
        print(n,'RL'[k],[(str(c[0]),round(c[1],2),round(c[2],1)) for c in C],'->',[str(c[0]) for c in ch])
        for c in ch:
            v=c[3][np.argsort(a[c[3]])]; last=-99; ids=[]
            for j in v:
                if a[j]-last>=3.5: ids.append([SQ[int(sq[j])],int(t[j]),round(float(a[j]-r['a']),1)]); last=a[j]
            out.append({'n':n,'side':'RL'[k],'day':str(c[0]),'dist':round(c[2],1),'ids':ids})
json.dump(out,open('/home/claude/slemani_shop_tools/data/probe.json','w')); print(len(out),'drives',sum(len(o['ids']) for o in out),'photos')
