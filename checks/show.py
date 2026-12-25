exec(open('/tmp/cmp.py').read().split("for j,(u0,u1)")[0])
from PIL import Image,ImageDraw,ImageFont
import glob
fp=next((f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans-Bold' in f or 'Inter' in f and 'Bold' in f),None); fr=next((f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if f.endswith('DejaVuSans.ttf')),fp); print(fp,fr)
F=lambda s,b=True: ImageFont.truetype(fp if b else fr,s)
R=next(r for r in D['N']['runs'] if r['id']=='n3'); ks=sorted(zip(R['w'],R['x'])); f=lambda u: float(np.interp(u,[k[0] for k in ks],[k[1] for k in ks]))
C={'white':(245,245,245),'grey':(150,153,158),'yellow':(240,214,120),'purple':(110,70,150),'blue':(150,190,225),'black':(45,45,48),'red/white':(225,120,110),'none':(205,205,205)}
now=[(-44.6,-32.0,'Grand Palace','white'),(-32.0,-23.5,'Grand Shoes','none'),(-23.5,-12.4,'Noona','white'),(-12.4,-8.2,'Kaiwan','red/white'),(-8.2,-5.3,'grey','grey'),(-5.3,3.5,'Babona','yellow'),(3.5,17.1,'Talary Bakhtiyary','grey'),(17.1,34.2,'Suli Center','white'),(34.2,48.6,'Darin','purple'),(48.6,53.8,'Barin','blue'),(53.8,60.0,'Leila','black')]
real=[(-45.8,-32.0,'Grand Palace + Shoes','white'),(-32.0,-23.6,'Noona','white'),(-23.6,-16.0,'Kaiwan','red/white'),(-16.0,-8.6,'grey','grey'),(-8.6,-1.0,'Babona','yellow'),(-1.0,13.5,'Talary Bakhtiyary','grey'),(13.5,29.4,'Suli Center','white'),(29.4,44.6,'Darin','purple'),(44.6,52.6,'Barin','blue'),(52.6,59.8,'Leila','black')]
W=1500; rows=[]
for u0,u1 in ((-46,-10),(-12,24),(22,58)):
    a,b=f(u0),f(u1); s=cv2.cvtColor(ST['N'][:,int(a):int(b)],cv2.COLOR_BGR2RGB); k=W/s.shape[1]; s=cv2.resize(s,(W,int(s.shape[0]*k)),interpolation=cv2.INTER_AREA); s=s[int(s.shape[0]*.05):]
    im=Image.new('RGB',(W,s.shape[0]+190),(17,18,22)); im.paste(Image.fromarray(s),(0,0)); d=ImageDraw.Draw(im); X=lambda u:(f(u)-a)*k
    for lab,L,y in (('Street',real,s.shape[0]+8),('OSM now',now,s.shape[0]+102)):
        for l,r,n,c in L:
            x0,x1=max(0,X(l)),min(W,X(r))
            if x1-x0<6: continue
            d.rectangle((x0+2,y,x1-3,y+80),fill=C[c]); t=(255,255,255) if c in('purple','black') else (20,20,24); z=30
            while z>15 and d.textlength(n,font=F(z))>x1-x0-14: z-=1
            if d.textlength(n,font=F(z))<=x1-x0-8: d.text(((x0+x1)/2,y+(50 if x0<150 else 40)),n,font=F(z),fill=t,anchor='mm')
        d.text((6,y+3),lab,font=F(21),fill=(0,0,0),stroke_width=4,stroke_fill=(255,225,77))
    for l,r,n,c in real:
        for q in (l,r):
            if 0<X(q)<W: d.line((X(q),0,X(q),s.shape[0]+88),fill=(255,225,77),width=4)
    rows.append(im)
H=sum(r.height for r in rows)+20*(len(rows)-1); o=Image.new('RGB',(W,H),(60,62,70)); y=0
for r in rows: o.paste(r,(0,y)); y+=r.height+20
o.save('/home/claude/next_road/north_block_3_buildings.png'); print(o.size)
