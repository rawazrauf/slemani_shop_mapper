exec(open('/tmp/yel.py').read().split("if __name__=='__main__'")[0])
from check_upload import draft
L=[]
for side,i,n,b,_ in draft():
    if side=='north' and i in (2,3): continue
    L.append((side[0].upper(),i,n,next(x for x in D[side[0].upper()]['b'] if x['id']==b['id'])))
print(len(L)); H=300; W=2400; rows=[]; row=[]; x=0
def cell(sd,i,n,b):
    R=D[sd]['runs'][b['k']]; xs=sorted(R['x'][w] for w in b['w']); st=ST[sd][:,max(0,int(xs[0])):int(xs[1])]; k=H/st.shape[0]; st=cv2.resize(st,(max(90,int(st.shape[1]*k)),H),interpolation=cv2.INTER_AREA); h=np.full((26,st.shape[1],3),35,np.uint8); cv2.putText(h,f"{sd}{i}-{n} {b['n'][:12]}",(3,19),0,.5,(255,255,255),1,cv2.LINE_AA); return np.vstack([h,st,np.zeros((8,st.shape[1],3),np.uint8)])
for q in L:
    c=cell(*q)
    if x+c.shape[1]+8>W: rows.append(np.hstack(row)); row=[]; x=0
    row+= [c,np.full((c.shape[0],8,3),(0,200,255),np.uint8)]; x+=c.shape[1]+8
rows.append(np.hstack(row)); rows=[cv2.copyMakeBorder(r,0,0,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]
for z in range(0,len(rows),4): cv2.imwrite(f'/tmp/c{z//4}.jpg',np.vstack(rows[z:z+4]),[1,88])
print(len(rows),'rows')
