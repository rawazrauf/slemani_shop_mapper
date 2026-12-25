exec(open('/tmp/yel.py').read().split("if __name__=='__main__'")[0])
def big(sd,run,u0,u1,P=22,v0=-8,v1=24):
    im,a,_,R=rect(sd,run,P,mu=30,v0=v0,v1=v1); s=1 if sd=='N' else -1; X=lambda u:int((u-a)*P); Y=lambda v:int((v1-v)*P if sd=='N' else (v-v0)*P); g=im.copy()
    for b in D[sd]['b']:
        if D[sd]['runs'][b['k']]['id']!=run: continue
        n=b['lv'] or 2; w=[R['w'][i] for i in b['w']]
        for (du,dv),c,t in (((0,0),(255,0,255),1),((-1.8*n,.5*n*s),(255,255,0),2)): cv2.rectangle(g,(X(w[0]+du),Y(b['v']+dv)),(X(w[1]+du),Y(b['v']+b['d']+dv)),c,t)
        cv2.putText(g,f"{b['n']} {b['lv']}",(X(min(w)-1.8*n)+3,Y(b['v']+4)),0,.5,(255,255,0),1,cv2.LINE_AA)
    for q in (im,g):
        for u in range(int(u0),int(u1)+1): cv2.line(q,(X(u),0),(X(u),14 if u%5==0 else 6),(255,255,255),2 if u%5==0 else 1); 
        for u in range(int(np.ceil(u0/5)*5),int(u1)+1,5): cv2.putText(q,str(u),(X(u)-12,30),0,.55,(255,255,255),2,cv2.LINE_AA)
        for v in range(int(v0)+1,int(v1),5): cv2.putText(q,str(v),(X(u0)+4,Y(v)),0,.45,(0,255,255),1,cv2.LINE_AA)
    return np.hstack([q[:,max(0,X(u0)):X(u1)] for q in (im,g)])
A=[big('S','s2',38,100),big('S','s7',-8,34),big('S','s12',-10,32)]
cv2.imwrite('/tmp/z1.png',A[0]); h=np.hstack(A[1:]); cv2.imwrite('/tmp/z2.png',h); print([x.shape for x in A])
cv2.imwrite('/tmp/z3.png',np.hstack([big('S','s2',18,46),big('S','s4',2,40)]))
R=next(r for r in D['S']['runs'] if r['id']=='s11'); b=next(b for b in D['S']['b'] if b['n']=='Red house'); w=[R['w'][i] for i in b['w']]; print(w)
cv2.imwrite('/tmp/z4.png',np.hstack([big('S','s11',min(w)-14,max(w)+10),big('N','n4',-28,14)]))
