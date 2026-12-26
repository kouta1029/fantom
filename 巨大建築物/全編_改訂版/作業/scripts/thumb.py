# サムネイル3案。使い方: python scripts/thumb.py
import sys;sys.path.insert(0,'scripts')
from lib import *
import live
from PIL import ImageFilter,ImageEnhance
OUTD='../投稿用/';os.makedirs(OUTD,exist_ok=True)
WH=(255,255,255);YE=(255,214,40);RE=(255,66,48)
def big(im,s,x,y,sz,col=WH,st=14,rot=0,edge=(4,8,16)):   # 左上(x,y)に縁取りの極太文字
    f=font(sz,900);b=f.getbbox(s,stroke_width=st);L=Image.new('RGBA',(b[2]-b[0]+80,b[3]-b[1]+80));d=ImageDraw.Draw(L);p=(40-b[0],40-b[1])
    d.text(p,s,font=f,fill=(*edge,255),stroke_width=st,stroke_fill=(*edge,255));sh=L.filter(ImageFilter.GaussianBlur(16));d.text(p,s,font=f,fill=(*col,255))
    for q in(sh,L):
        q=q.rotate(rot,Image.BICUBIC,expand=True) if rot else q;im.paste(q.convert('RGB'),(int(x-40),int(y-40)),q.getchannel('A'))
    return x+b[2]-b[0]-st*2
def pop(im,c=1.12,s=1.25,b=1.1):return ImageEnhance.Brightness(ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(c)).enhance(s)).enhance(b)
def lshade(im,k=.8,w=.62):
    a=(np.clip(1-np.arange(W)/W/w,0,1)**1.1*255*k)[None].repeat(H,0).astype('uint8');im.paste((2,5,12),(0,0,W,H),Image.fromarray(a))
def save(im,n):
    im=im.convert('RGB').resize((1280,720),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,60,2));im.save(OUTD+n+'.jpg',quality=93,subsampling=0);return im
def A():
    m=pop(Image.open('seq/thumb/0.png').convert('RGB'),1.1,1.35,1.22);im=m.transform((W,H),Image.AFFINE,(1.0,0,-330,0,1.0,0),Image.BICUBIC);lshade(im,.85,.5)
    big(im,'高さ',70,70,200);big(im,'9万',60,330,330,YE,18);big(im,'6000km',60,690,290,YE,18);return save(im,'A_高さ9万6000km')
def B():
    im=pop(live.snap(5.5,lambda k:9e9,7).convert('RGB') if 0 else full(sq('snap',122),1.02),1.15,1.2,1.75)
    g=Image.new('RGB',(W,H));ImageDraw.Draw(g).ellipse((700,350,1220,830),fill=(150,34,16));im=Image.fromarray(np.clip(np.asarray(im).astype(int)+np.asarray(g.filter(ImageFilter.GaussianBlur(130))),0,255).astype('uint8'))
    im=im.transform((W,H),Image.AFFINE,(1,0,0,0,1,-60),Image.BICUBIC)
    big(im,'今の糸では',90,60,230,WH,18);big(im,'切れる',90,690,380,YE,20);big(im,'必要な強さは9.7倍',1000,60+30,105,WH,10) if 0 else None;return save(im,'B_今の糸では切れる')
def C():
    w=1200;x0=330;y0=2640-w*9/16;im=Image.open(P+'tilt.png').convert('RGB').resize((W,H),Image.LANCZOS,box=(x0,y0,x0+w,y0+w*9/16));x=round((1224-x0)*W/w);y=round((2521-y0)*W/w)
    im=pop(im,1.12,1.35,1.0);a=np.asarray(im).astype(np.float32);v=np.linspace(0,1,H)[:,None,None];k=np.clip(1-v/.62,0,1)**.8;a=a*(1-k*.86)+np.array([4,14,40])*k*.86;im=Image.fromarray(a.clip(0,255).astype('uint8'))
    g=Image.new('L',(W,H));ImageDraw.Draw(g).line((x,0,x,y),fill=255,width=16);gl=g.filter(ImageFilter.GaussianBlur(16));im.paste((150,205,255),(0,0,W,H),gl);ImageDraw.Draw(im).line((x,0,x,y),fill=(255,255,255),width=9)
    big(im,'なぜ',70,70,310,WH,18);big(im,'建たない？',70,420,268,YE,18);return save(im,'C_なぜ建たない')
def A2(ver=1):    # 一瞬で伝わる版: 大きな地球・光る1本の糸・昇る機体 + 題名だけ
    k=1.20;dx,dy=(190,-70);m=Image.open('seq/thumb/b0.png').convert('RGB');im=m.transform((W,H),Image.AFFINE,(1/k,0,(960-(960+dx))/k+960-960/k,0,1/k,(540-(540+dy))/k+540-540/k),Image.BICUBIC)
    T=lambda x,y:(960+dx+(x-960/1)*k+0,540+dy+(y-540)*k) if 0 else ((x-((960-(960+dx))/k+960-960/k))*k,(y-((540-(540+dy))/k+540-540/k))*k)
    a=np.asarray(pop(im,1.08,1.45,1.3)).astype(np.float32);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);v=yy/H
    a+=np.stack([6+4*v,16+26*v,44+62*v],-1)*(1-np.clip(a.max(2,keepdims=True)/90,0,1))                       # 真っ黒を避けた濃い青の空
    p0,p1=T(1180,957),T(1638,102);d=((xx-p0[0])*(p1[1]-p0[1])-(yy-p0[1])*(p1[0]-p0[0]))/math.dist(p0,p1);L=math.dist(p0,p1);on=1/(1+np.exp(-(((xx-p0[0])*(p1[0]-p0[0])+(yy-p0[1])*(p1[1]-p0[1]))/L-20)/22))
    g=(np.exp(-(d/26)**2)*.55+np.exp(-(d/85)**2)*.38)*on;a+=(g*(1-.75*np.clip((a.mean(2)-70)/120,0,1)*(np.abs(d)>16)))[...,None]*np.array([70,170,255])
    im=Image.fromarray(a.clip(0,255).astype('uint8'))
    f=font(236,900);b=f.getbbox('2050年');bw,bh=b[2]-b[0],b[3]-b[1];d=ImageDraw.Draw(im)      # 赤い帯に白文字の「2050年」
    d.rectangle((0,0,64+bw+56,bh+70),fill=(222,28,36));d.text((64-b[0],36-b[1]),'2050年',font=f,fill=WH)
    big(im,'宇宙',56,310,330,WH,22)
    big(im,'エレベーター',56,680,212,YE,18)
    return save(im,'サムネイル')
def POV(n,mode):    # 視聴者視点: 透明な床に立ち、足元の地球を見下ろす
    m=Image.open('seq/thumb/pov.png').convert('RGBA');yy,xx=np.mgrid[0:H,0:W].astype(np.float32);v=yy/H
    bg=np.stack([5+4*v,14+14*v,40+34*v],-1);rn=np.random.default_rng(5);st=np.zeros((H,W),np.float32)
    for _ in range(420):st[rn.integers(0,H),rn.integers(0,W)]=rn.uniform(90,255)*2
    st=np.asarray(Image.fromarray(st.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32)*2.2;im=Image.fromarray((bg+st[...,None]).clip(0,255).astype('uint8'))
    a=np.asarray(m.getchannel('A')).astype(np.float32);im.paste(m.convert('RGB'),(0,0),m);b=np.asarray(pop(im,1.10,1.5,1.32)).astype(np.float32)
    w=(np.asarray(m.convert('RGB')).min(2)>225)&(a>250)&~((yy>590)&(xx>1000)&(xx<1540));w=Image.fromarray((w*255).astype('uint8')).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(7))
    for q,k,c in((12,1.1,(70,165,255)),(45,1.6,(30,120,255))):b+=np.asarray(w.filter(ImageFilter.GaussianBlur(q))).astype(np.float32)[...,None]/255*k*np.array(c)
    im=Image.fromarray(b.clip(0,255).astype('uint8'));lshade(im,.35,.45)
    def band(s_,x,y,sz,c=(222,28,36),p=26):
        f=font(sz,900);q=f.getbbox(s_);d=ImageDraw.Draw(im);d.rectangle((0,y,x+q[2]-q[0]+p*1.6,y+q[3]-q[1]+2*p),fill=c);d.text((x-q[0],y+p-q[1]),s_,font=f,fill=WH);return y+q[3]-q[1]+2*p
    if mode:
        band('2050年',60,0,236,p=34);big(im,'乗れる？',50,365,236,YE,22);band('宇宙エレベーター',60,705,104,(20,92,220),28)
    else:
        band('2050年',60,0,236,p=34);big(im,'宇宙',56,310,330,WH,22);big(im,'エレベーター',56,690,150,YE,18)
    return save(im,n)
if __name__=='__main__':
    OUTD='../投稿用/サムネイル候補/';os.makedirs(OUTD,exist_ok=True)
    R=[POV('視聴者視点_乗れる',1),POV('視聴者視点_宇宙エレベーター',0),Image.open('../投稿用/サムネイル.jpg')];o=Image.new('RGB',(1290,1010),(24,24,24))
    o.paste(R[0].resize((1280,720)),(0,0))
    for k,r in enumerate(R):o.paste(r.resize((400,225),Image.LANCZOS),(10+k*425,730));o.paste(r.resize((120,68),Image.LANCZOS),(10+k*425,950-0-0+0-8+0))
    o.save(sys.argv[1],quality=92)
