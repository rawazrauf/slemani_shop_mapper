import pickle,numpy as np,datetime as dt,collections,json
P=pickle.load(open('/tmp/pick.pkl','rb')); LEG=pickle.load(open('/tmp/leg.pkl','rb')); CR=pickle.load(open('/tmp/cross.pkl','rb')); TOD=dt.date(2026,12,24); KX,KY=111320*np.cos(np.radians(35.56)),110950
F=[]
for n in sorted({k[0] for k in LEG}):
    r=P[n-1]; o=dict(n=n,r=r)
    S=[]
    for i,s in enumerate('RL'):
        dr={k[2]:v for k,v in LEG.items() if k[0]==n and k[1]==s}; y=r['side'][i]
        new=max(dr); best=max(dr,key=lambda d:min(1,dr[d]['med']/130)+.3*dr[d]['per']/3)
        S.append(dict(new=new,best=best,med=max(v['med'] for v in dr.values()),none=min(v['none'] for v in dr.values()),cross=max(CR[n,s,d][0] for d in dr),passes=sum(1 for d,c,m in y['days'] if c>=.85 and d>='2026-06')))
    age=[(TOD-dt.date.fromisoformat(x['new'])).days for x in S]; fresh=np.mean([np.clip(1-(a-50)/220,0,1) for a in age]); leg=np.mean([min(1,x['med']/130) for x in S]); ps=np.mean([min(1,x['passes']/2) for x in S]); 
    ph=.45*fresh+.35*leg+.2*ps; shops=[1.1*x['cross'] for x in S]; ds=sum(shops)/r['len']*100; yld=.75*min(1,ds/14)+.25*min(1,min(shops)/max(1,max(shops))/.5); nb=sum(y['osmb'] for y in r['side']); bl=.7*min(1,r['onb']/.6)+.3*min(1,nb/11)
    o.update(ph=ph,fresh=fresh,leg=leg,bl=bl,nb=int(nb),div=r['div'],yld=yld,shops=[round(x) for x in shops],S=S,score=100*(.30*ph+.25*bl+.20*r['div']+.25*yld)); F.append(o)
F.sort(key=lambda o:-o['score']); pickle.dump(F,open('/tmp/final.pkl','wb'))
if __name__=='__main__':
    for o in F: r=o['r']; print(f"{o['score']:.0f} #{o['n']} {(r['name'] or str(r['ways'][0]))[:22]} {r['len']:.0f}m photos {o['ph']:.2f} (fresh {o['fresh']:.2f} leg {o['leg']:.2f}) bld {o['bl']:.2f} ({r['onb']:.0%}, {o['nb']}) div {o['div']:.2f} yield {o['yld']:.2f} shops {o['shops']} new {[x['new'] for x in o['S']]} passes {[x['passes'] for x in o['S']]}")
