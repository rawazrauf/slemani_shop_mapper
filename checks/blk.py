import sys; sys.path.insert(0,'/tmp')
exec(open('/tmp/lean.py').read().split("print('walls")[0])
LU,LV=-1.8,.5
def per(run,sd):
    R=next(r for r in D[sd]['runs'] if r['id']==run); s=1 if sd=='N' else -1; L=[b for a,r,b in B if r is R]; 
    if not L: return
    gu,gv=G[run][:2]
    def f(kind,o):
        x=[]
        for b in L:
            n=b['lv']; du,dv=LU*n,LV*n*s; w0,w1=R['w'][b['w'][0]]+du,R['w'][b['w'][1]]+du
            if kind=='u': x+=[line(gu,run,(w+o,b['v']+dv+1),(w+o,b['v']+b['d']+dv-1)) for w in (w0,w1)]
            else: v=b['v']+dv+(b['d'] if kind=='b' else 0)+o; x.append(line(gv,run,(w0,v),(w1,v)))
        return np.nanmean(x)
    r=[run,len(L),'bk',R['bk']]
    for kind,rng in (('u',np.arange(-4,4.1,.4)),('f',np.arange(-4,4.1,.4)),('b',np.arange(-5,6.1,.4))):
        y=np.array([f(kind,o) for o in rng]); k=np.argsort(-y)[:3]; r+= [kind,[(round(float(rng[i]),1),round(float(y[i]),2)) for i in k]]
    print(*r)
for sd in 'NS':
    for R in D[sd]['runs']: per(R['id'],sd)
def draw2(sd,run,PX=10,v0=-7,v1=26,mod=None):
    im,a,_,R=rect(sd,run,PX,v0=v0,v1=v1); H,W=im.shape[:2]; X=lambda u:int((u-a)*PX); Y=lambda v:int((v1-v)*PX if sd=='N' else (v-v0)*PX); s=1 if sd=='N' else -1
    top=np.full((40,W,3),30,np.uint8)
    for u in range(int(math.ceil(a/5)*5),int(a+W/PX)+1,5): cv2.line(top,(X(u),28),(X(u),40),(255,255,255),1); cv2.putText(top,str(u),(X(u)-12,22),0,.5,(255,255,255),1,cv2.LINE_AA)
    raw=im.copy()
    for v in range(-5,int(v1)+1,5):
        for q in (im,raw): cv2.line(q,(0,Y(v)),(10,Y(v)),(0,255,255),1); cv2.putText(q,str(v),(12,Y(v)+5),0,.42,(0,255,255),1,cv2.LINE_AA)
    for b in D[sd]['b']:
        if D[sd]['runs'][b['k']]['id']!=run: continue
        n=b['lv'] or 2; du,dv=LU*n,LV*n*s; u0,u1=R['w'][b['w'][0]],R['w'][b['w'][1]]; f,e=b['v'],b['v']+b['d']
        P=[(X(u0),Y(f)),(X(u1),Y(f)),(X(u1),Y(e)),(X(u0),Y(e))]; Q=[(X(u0+du),Y(f+dv)),(X(u1+du),Y(f+dv)),(X(u1+du),Y(e+dv)),(X(u0+du),Y(e+dv))]
        cv2.polylines(im,[np.array(Q)],True,(255,255,0),1,cv2.LINE_AA); cv2.line(im,P[0],P[1],(255,0,255),1)
        cv2.putText(im,f"{b['n'][:10]} {b['lv']}",(X(min(u0,u1))+1,Y(-3.5)+(13 if b['w'][0]%2 else 0)),0,.42,(255,190,255),1,cv2.LINE_AA)
    return np.vstack([top,raw,np.full((4,W,3),90,np.uint8),im])
def out(runs,f,**k):
    L=[draw2(r[0].upper(),r,**k) for r in runs]; h=max(i.shape[0] for i in L); cv2.imwrite(f,np.hstack([cv2.copyMakeBorder(i,0,h-i.shape[0],0,8,cv2.BORDER_CONSTANT) for i in L])); print(f,cv2.imread(f).shape)
if __name__=='__main__':
    out(['s2'],'/tmp/w1.png'); out(['s4'],'/tmp/w2.png'); out(['s11'],'/tmp/w3.png'); out(['s9','s13'],'/tmp/w4.png'); out(['s10','s12','s7'],'/tmp/w5.png'); out(['s3','s6'],'/tmp/w6.png')
    out(['n2','n4','n6'],'/tmp/w7.png'); out(['n8','n11','n13'],'/tmp/w8.png'); out(['n3'],'/tmp/w9.png'); out(['n5'],'/tmp/w10.png',v1=30); out(['n9','n10'],'/tmp/w11.png'); out(['n12'],'/tmp/w12.png'); out(['n14'],'/tmp/w13.png'); out(['n15'],'/tmp/w14.png')
