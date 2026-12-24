import glob,os,sys,pickle
from PIL import Image,ImageDraw,ImageFont
P=pickle.load(open('/tmp/pick.pkl','rb')); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def row(fs,h,W):
    ims=[]; 
    for f in fs:
        i=Image.open(f).convert('RGB'); i=i.resize((max(1,round(i.width*h/i.height)),h)); ims.append(i)
    out=[];cur=[];x=0
    for i in ims:
        if i.width>W: i=i.resize((W,round(i.height*W/i.width)))
        if x+i.width>W: out.append(cur);cur=[];x=0
        cur.append(i);x+=i.width+3
    if cur: out.append(cur)
    return out
def sheet(n,W=1560,ph=150,ch=62,maxp=16):
    r=P[n-1]; bl=[]
    for d in sorted(glob.glob(f'/tmp/pv/{n}_*')):
        p=sorted(glob.glob(d+'/p*.jpg'))[:maxp]; s=sorted(glob.glob(d+'/s*.jpg')); bl.append((f"{n} {r['name'] or r['ways'][0]}  {os.path.basename(d)}",row(p,ph,W)[:2],row(s,ch,W)[:3]))
    H=sum(20+len(a)*(ph+3)+len(b)*(ch+3) for _,a,b in bl); im=Image.new('RGB',(W,H),'#111'); dr=ImageDraw.Draw(im); y=0
    for t,a,b in bl:
        dr.text((4,y+2),t,fill='#ffd040',font=F); y+=20
        for g,h in ((a,ph),(b,ch)):
            for L in g:
                x=0
                for i in L: im.paste(i,(x,y)); x+=i.width+3
                y+=h+3
    return im
for n in map(int,sys.argv[1:]): sheet(n).save(f'/tmp/c{n}.jpg',quality=82)
