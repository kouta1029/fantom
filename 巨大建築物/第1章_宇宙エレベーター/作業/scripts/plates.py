import numpy as np,sqlite3,os,struct
from PIL import Image,ImageDraw,ImageFilter
W='作業/';P=W+'plates/'
def A(p):return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def sv(a,n):Image.fromarray(np.clip(a,0,255).astype('uint8')).save(P+n)
def feather(shape,box,f):
    m=Image.new('L',(shape[1],shape[0]),0);ImageDraw.Draw(m).rectangle(box,fill=255);return np.asarray(m.filter(ImageFilter.GaussianBlur(f))).astype(np.float32)[...,None]/255
def clone(a,box,dx,dy=0,f=5):
    m=feather(a.shape,box,f);s=np.roll(a,(-dy,-dx),(0,1));return a*(1-m)+s*m
# 1-1映像から海上拠点を切り抜き
f0=A(W+'f0.png');m=Image.new('L',(3840,2160),0);d=ImageDraw.Draw(m)
for s in range(0,84):d.ellipse([2*(255),2*(531+s),2*(1684),2*(806+s)],fill=255)
d.polygon([2*v for v in(715,615,878,532,930,528,930,508,992,508,992,528,1045,532,1200,615)],fill=255)
m=m.resize((1920,1080),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
Image.merge('RGBA',(*Image.fromarray(f0.astype('uint8')).split(),m)).crop((240,495,1700,900)).save(P+'port.png')   # 索の付け根 = (720,14)
# 終点ステーション(環)と、地球だけの宇宙背景
f=A(W+'f13.png');l=f.max(2);reg=Image.new('L',(1920,1080),0);d=ImageDraw.Draw(reg);d.ellipse([435,205,1478,482],fill=255);d.rectangle([835,150,1085,600],fill=255)
al=np.clip((l-26)/40,0,1)*np.asarray(reg)/255
al=np.asarray(Image.fromarray((al*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8)))
Image.fromarray(np.dstack([f.astype('uint8'),al])).crop((430,150,1490,604)).save(P+'ring.png') # 索 = (530,450)
s=f.copy();s=clone(s,(940,590,980,1080),70,0,4)
xg=np.clip((np.arange(1920)-425)/1070,0,1)[None,:,None];L0=np.median(s[140:610,330:420],1,keepdims=True);R0=np.median(s[140:610,1500:1590],1,keepdims=True)
blk=np.zeros_like(s);blk[140:610]=np.median(L0,0)*(1-xg)+np.median(R0,0)*xg;blk[:140]=blk[140];blk[610:]=blk[609];rng=np.random.default_rng(2)
for _ in range(60):
    x,y=rng.integers(420,1500),rng.integers(140,610);blk[y,x]=rng.uniform(50,150)
s2=s*(1-feather(s.shape,(425,140,1495,612),10))+blk*feather(s.shape,(425,140,1495,612),10);sv(s2,'space.png')
# 1-4 背景: 曲がった索と付属物を消す
a=A(W+'s04.png')
for b,dx,ft in(((870,20,1020,260),-190,24),((930,20,1050,520),185,20),((955,495,1095,606),190,10),((1003,560,1058,1000),95,7)):a=clone(a,b,dx,0,ft)
sv(a,'earth.png')
# 1-10 背景: 二重の索と上部機器、拠点を消し、基準形の拠点へ置き換え
a=A(W+'s10.png')
for b,dx,ft in(((1190,-60,1420,195),260,18),((1205,170,1245,1040),60,7)):a=clone(a,b,dx,0,ft)
bx=(925,990,1522,1138);mm=feather(a.shape,bx,14);src=np.roll(a,590,1)
lo=lambda z:np.asarray(Image.fromarray(np.clip(z,0,255).astype('uint8')).resize((64,36),Image.BOX).resize((2048,1152),Image.BICUBIC)).astype(np.float32)
row=(a[:,700:915].mean(1)+a[:,1535:1700].mean(1))/2;row=np.stack([np.convolve(np.pad(row[:,c],10,'edge'),np.ones(21)/21,'valid') for c in range(3)],1)
hi=src-src[:,925:1522].mean(1,keepdims=True)
hl=np.stack([np.asarray(Image.fromarray(hi[...,c]).filter(ImageFilter.GaussianBlur(18)) if 0 else lo(hi[...,c:c+1].repeat(3,2)+128)[...,0])-128 for c in range(3)],2)
xg=np.clip((np.arange(2048)-915)/620,0,1)[None,:,None]
bl=a[:,860:915].mean(1,keepdims=True)*(1-xg)+a[:,1535:1590].mean(1,keepdims=True)*xg
a=a*(1-mm)+(bl+hi-hl)*mm
im=Image.fromarray(np.clip(a,0,255).astype('uint8'));p=Image.open(P+'port.png');k=560/1460;p=p.resize((560,int(405*k*.72)),Image.LANCZOS)
pa=np.asarray(p).astype(np.float32);pa[...,:3]=pa[...,:3]*.92+np.array([18,24,30])*.6;p=Image.fromarray(np.clip(pa,0,255).astype('uint8'))
X,Y=1224-int(720*k),1016
sh=Image.new('L',im.size,0);ImageDraw.Draw(sh).ellipse([X+4,Y+62,X+556,Y+122],fill=110);im.paste((20,40,62),(0,0),sh.filter(ImageFilter.GaussianBlur(6)));im.paste(p,(X,Y),p)
# 上へ宇宙を継ぎ足す
H=1500;top=np.asarray(im)[:6].mean(0);ext=np.zeros((H,2048,3),np.float32);t=np.linspace(0,1,H)[:,None,None]**1.0
row=np.asarray(Image.fromarray(top[None].astype('uint8')).filter(ImageFilter.GaussianBlur(0))).astype(np.float32)
k=np.ones(121)/121;row=np.stack([np.convolve(np.pad(top[:,c],60,'edge'),k,'valid') for c in range(3)],1)
ext=np.array([3,4,7])*(1-np.clip((t-.45)/.55,0,1)**1.6)+row[None]*np.clip((t-.45)/.55,0,1)**1.6
ext+=rng.normal(0,1.1,ext.shape[:2])[...,None]
full=np.vstack([ext,np.asarray(im).astype(np.float32)]);
for _ in range(260):
    x,y=rng.integers(0,2048),rng.integers(0,1400);full[y:y+2,x:x+2]+=rng.uniform(30,130)*(1-y/1600)
# 継ぎ目をなじませる
b=np.asarray(Image.fromarray(np.clip(full[H-60:H+60],0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(14))).astype(np.float32);w=np.clip(1-np.abs(np.arange(-60,60))/55,0,1)[:,None,None];full[H-60:H+60]=full[H-60:H+60]*(1-w)+b*w
sv(full,'tilt.png')  # 高さ 1500+1152, 索 x=1224, 付け根 y=1500+1016+4
# 地図: 太平洋中心の正距円筒 (Natural Earth, QGIS同梱)
q=os.path.expanduser('~/AppData/Local/Programs/OSGeo4W/apps/qgis/resources/data/world_map.gpkg').replace(os.sep,'/')
c=sqlite3.connect('file:'+q+'?mode=ro',uri=True);MW,MH=3840,1920;mp=Image.new('L',(MW,MH),0);d=ImageDraw.Draw(mp);C=160
def geom(b):
    if b[0]==0:o=38;e='<'
    else:o=8+{0:0,1:32,2:48,3:48,4:64}[(b[3]>>1)&7];e='<' if b[o] else '>'
    T=struct.unpack_from(e+'I',b,o+1)[0];D=3 if (T//1000 in(1,2) or T>>30) else 2;D=4 if T//1000==3 else D;o+=5;n=struct.unpack_from(e+'I',b,o)[0];o+=4
    for _ in range(n):
        o+=5;r=struct.unpack_from(e+'I',b,o)[0];o+=4;R=[]
        for _ in range(r):
            k=struct.unpack_from(e+'I',b,o)[0];o+=4;R.append(np.frombuffer(b,e+'f8',D*k,o).reshape(-1,D)[:,:2]);o+=8*D*k
        yield R
for (g,) in c.execute('select geom from countries'):
    for R in geom(g):
        for s in(-360,0,360):
            for j,r in enumerate(R):
                x=(r[:,0]-C+180+s)/360*MW;y=(90-r[:,1])/180*MH
                if x.max()>0 and x.min()<MW:d.polygon(list(zip(x,y)),fill=0 if j else 255)
mp.save(P+'map.png')
w=Image.new('RGB',(1920,1640));w.paste(Image.open(P+'earth.png').resize((960,540)),(0,0));w.paste(Image.open(P+'space.png').resize((960,540)),(960,0));w.paste(Image.open(P+'tilt.png').resize((834,1080)),(0,545))
for n,x,y,z in(('port.png',860,560,(730,202)),('ring.png',860,780,(530,227))):
    i=Image.open(P+n).resize(z);w.paste((120,60,120),(x,y,x+z[0],y+z[1]));w.paste(i,(x,y),i)
w.paste(mp.resize((960,480)),(860,1040));w.save(W+'chk.jpg')
