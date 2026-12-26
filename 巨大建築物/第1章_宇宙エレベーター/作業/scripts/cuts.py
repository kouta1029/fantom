import sys,os,json,subprocess,math,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1920,1080,24
D='作業/';P=D+'plates/';Fo='C:/Windows/Fonts/'
TM=json.load(open(D+'audio/timing.json',encoding='utf8'))
DUR={'01':14.0,'02':345/24,**{k:v['dur'] for k,v in TM.items()}}
N={k:round(v*FPS) for k,v in DUR.items()}
def ss(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def lin(a,b,t):return min(1,max(0,(t-a)/(b-a)))
@functools.lru_cache(None)
def font(sz,w=700,serif=0):
    f=ImageFont.truetype(Fo+('NotoSerifJP-VF.ttf' if serif else 'NotoSansJP-VF.ttf'),sz);f.set_variation_by_axes([w]);return f
@functools.lru_cache(None)
def img(p):return Image.open(p).convert('RGBA' if p.endswith(('port.png','ring.png')) else 'RGB')
@functools.lru_cache(None)
def scaled(p,w,h):return img(p).resize((w,h),Image.LANCZOS)
@functools.lru_cache(None)
def layer(s,sz,col,w=700,serif=0,shadow=0,track=0):
    f=font(sz,w,serif);adv=[f.getlength(c)+track for c in s];tw=int(sum(adv))+80;L=Image.new('RGBA',(tw,sz*2+40),(0,0,0,0))
    def dr(d,c):
        if track:
            x=40
            for ch,a in zip(s,adv):d.text((x,20+sz),ch,font=f,fill=c,anchor='lm');x+=a
        else:d.text((40,20+sz),s,font=f,fill=c,anchor='lm')
    if shadow:
        S=Image.new('L',L.size,0);dr(ImageDraw.Draw(S),255);S=S.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*shadow)));L.putalpha(S)
        T=Image.new('RGBA',L.size,(*col,0));dr(ImageDraw.Draw(T),(*col,255));L=Image.alpha_composite(L,T)
    else:
        L=Image.new('RGBA',L.size,(*col,0));dr(ImageDraw.Draw(L),(*col,255))
    return L
def text(im,s,x,y,sz,col=(240,243,246),a=1,anc='m',**k):
    if a<=0.003:return
    L=layer(s,sz,col,**k);w=L.width-80;x0={'m':x-w/2,'l':x,'r':x-w}[anc]-40
    m=L.getchannel('A');m=m if a>=1 else m.point(lambda v:int(v*a));im.paste(L,(round(x0),round(y-20-sz)),m)
def put(im,L,x,y,a=1):
    m=L.getchannel('A');m=m if a>=1 else m.point(lambda v:int(v*a));im.paste(L,(round(x),round(y)),m)
def crop(src,x,y,w):
    k=w/W;return src.transform((W,H),Image.AFFINE,(k,0,x,0,k,y),Image.BICUBIC)
def cable(im,x,y0,y1,w=1.8,a=1,auto=True,col=(205,210,214)):
    y0,y1=max(0,int(y0)),min(H,int(y1))
    if y1<=y0 or a<=0:return
    c0=int(math.floor(x-w/2));c1=int(math.ceil(x+w/2));b=np.asarray(im.crop((c0,y0,c1,y1))).astype(np.float32)
    cov=np.clip(np.minimum(np.arange(c0,c1)+1,x+w/2)-np.maximum(np.arange(c0,c1),x-w/2),0,1)[None,:,None]*a
    if auto:
        l=b.mean((1,2));k=max(1,min(41,len(l)|1));l=np.convolve(np.pad(l,k//2,'edge'),np.ones(k)/k,'valid')[:len(l)]
        q=np.clip((l-95)/50,0,1)[:,None,None];c=np.array(col)*(1-q)+np.array([38,42,47])*q
    else:c=np.array(col,np.float32)
    im.paste(Image.fromarray(np.clip(b*(1-cov)+c*cov,0,255).astype('uint8')),(c0,y0))
def seg(im,p,q,col,a,w=2,prog=1,dash=0):
    if a<=0 or prog<=0:return
    q=(p[0]+(q[0]-p[0])*prog,p[1]+(q[1]-p[1])*prog)
    x0,y0=int(min(p[0],q[0]))-6,int(min(p[1],q[1]))-6;x1,y1=int(max(p[0],q[0]))+7,int(max(p[1],q[1]))+7
    M=Image.new('L',((x1-x0)*2,(y1-y0)*2),0);d=ImageDraw.Draw(M);L=math.dist(p,q);f=lambda s:(2*(p[0]+(q[0]-p[0])*s/L-x0),2*(p[1]+(q[1]-p[1])*s/L-y0))
    if dash and L>0:
        s=0
        while s<L:d.line([f(s),f(min(L,s+dash*.55))],fill=int(255*a),width=round(w*2));s+=dash
    elif L>0:d.line([f(0),f(L)],fill=int(255*a),width=round(w*2))
    M=M.resize((x1-x0,y1-y0),Image.LANCZOS);im.paste(col,(x0,y0),M)
def box(im,b,col,a,fill=None,fa=0,r=4,w=2):
    if a<=0:return
    M=Image.new('L',(W,H),0);d=ImageDraw.Draw(M)
    if fill:
        d.rounded_rectangle(b,r,fill=int(255*a*fa));im.paste(fill,(0,0),M);M=Image.new('L',(W,H),0);d=ImageDraw.Draw(M)
    if w:d.rounded_rectangle(b,r,outline=int(255*a),width=w);im.paste(col,(0,0),M)
@functools.lru_cache(None)
def grad(top,bot,seed=1,amp=1.2):
    t=np.linspace(0,1,H)[:,None,None];g=np.array(top)*(1-t)+np.array(bot)*t+np.zeros((H,W,3));g+=np.random.default_rng(seed).normal(0,amp,(H,W))[...,None]
    return Image.fromarray(np.clip(g,0,255).astype('uint8'))
@functools.lru_cache(None)
def vign(h,strength):   # 下側を暗く落として文字を読ませる
    a=np.zeros((H,W),np.float32);a[H-h:]=(np.linspace(0,1,h)**1.3*strength*255)[:,None];return Image.fromarray(a.astype('uint8'))
def concept(im,a=1,s='構想イメージ'):
    L=layer(s,32,(236,240,243),500,0,1.6);w=L.width-80
    text(im,s,W-64,H-62,32,(236,240,243),a,'r',w=500,shadow=1.6)
FG=(238,242,245);MU=(158,174,188)

def c01(t,i):
    im=Image.open(D+f'v01/{min(336,i+1):03d}.jpg').convert('RGB')
    a=ss(2,2.6,t)*(1-ss(4.8,5.4,t))
    text(im,'第1章',80,H-172,38,(232,237,241),a,'l',w=500,shadow=1.8,track=4)
    text(im,'未着工という現在地',78,H-96,72,FG,a,'l',w=700,serif=1,shadow=1.8,track=3)
    concept(im)
    return Image.blend(Image.new('RGB',(W,H)),im,lin(0,.4,t)) if t<.4 else im

@functools.lru_cache(None)
def paper():
    r=np.random.default_rng(5);g=np.zeros((H,W),np.float32)
    for k,a in((8,2.2),(60,2.0),(1,1.6)):
        n=Image.fromarray(r.normal(128,40,(H//k+1,W//k+1)).clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC);g+=(np.asarray(n).astype(np.float32)-128)/40*a
    return Image.fromarray(np.clip(np.array([238,230,212])+g[...,None],0,255).astype('uint8'))
def c02(t,i):
    im=paper().copy();NV=(27,45,78);LN=(92,104,126);AY=590
    l=.22+.78*ss(1.4,2.2,t);l*=1-.35*(ss(5.7,6.3,t)-ss(12.3,13,t))
    c=.10+.90*ss(5.7,6.5,t);c*=1-.35*(ss(10.1,10.7,t)-ss(12.3,13,t))
    r=.10+.90*ss(10.15,10.95,t)
    text(im,'公式構想値（2012年）',W/2,118,46,NV,.35+.65*ss(.1,1,t),w=600,track=2)
    seg(im,(W/2-330,160),(W/2+330,160),LN,.6,1.5)
    X=(330,950,1572)
    text(im,'公表',X[0],292,40,LN,l,w=500);text(im,'2012年2月',X[0],384,84,NV,l,w=800);text(im,'『季刊大林』第53号',X[0],480,48,NV,l,w=600)
    box(im,(62,236,598,530),NV,ss(2.2,3,t)*(1-ss(5.3,5.9,t))*.8,w=2)
    text(im,'技術課題を解いた後',X[1],292,40,LN,c,w=500);text(im,'2025年',X[1],384,84,NV,c,w=800);text(im,'着工できれば',X[1],480,58,NV,c,w=800)
    seg(im,(X[1]-176,522),(X[1]+176,522),NV,c,4,ss(8.6,9.4,t))
    text(im,'供用の想定',X[2],292,40,LN,r,w=500);text(im,'2050年から',X[2],384,84,NV,r,w=800);text(im,'静止軌道ステーションを供用',X[2],480,42,NV,r,w=600)
    # 点線の軸: 条件付き想定
    for k in range(2):
        a,b=X[k]+26,X[k+1]-30;seg(im,(a,AY+40),(b,AY+40),LN,.16,3,1,18)
    p1=ss(5.9,7.7,t);p2=ss(8.5,10.5,t)
    for k,p in((0,p1),(1,p2)):
        a,b=X[k]+26,X[k+1]-30;seg(im,(a,AY+40),(b,AY+40),NV,1,4,p,18)
        if p>.02:
            e=a+(b-a)*p;seg(im,(e-18,AY+26),(e+4,AY+40),NV,1,4);seg(im,(e-18,AY+54),(e+4,AY+40),NV,1,4)
    d=ImageDraw.Draw(im)
    for k,v in enumerate((l,c,r)):
        q=tuple(round(238*(1-v)+n*v) for n in NV);x=X[k];d.ellipse((x-12,AY+28,x+12,AY+52),fill=q if k==0 else (238,230,212),outline=q,width=4)
    a=ss(12.3,13.0,t);text(im,'25年工期という条件付き想定',W/2,812,68,NV,a,w=800);
    text(im,'2026年12月時点：未着工・着工時期未定',W/2,908,38,LN,a,w=500)
    if t>DUR['02']-.4:im=Image.blend(im,Image.new('RGB',(W,H),(38,51,63)),ss(DUR['02']-.4,DUR['02']-.04,t))
    return im

def c03(t,i):
    im=Image.new('RGB',(W,H),(38,51,63))
    k=None
    if 3.0<=t<6.06:k=('英語版サイト','2050年までの建設計画',150)
    elif 6.06<=t<12.46:k=('2025年12月の取材','『2050年以降の実用化』',150)
    elif t>=12.46:k=('公式な改定','未確認',190)
    if k:
        text(im,k[0],W/2,408,84,(190,204,216),w=700);text(im,k[1],W/2,590,k[2],(255,255,255),w=900)
    return im

@functools.lru_cache(None)
def staf(n,w):
    s=Image.open(D+f'sta/{n:04d}.png').convert('RGBA');return s.resize((w,round(w*900/1100)),Image.LANCZOS)
def c04(t,i):
    T=DUR['04']
    def A():
        s=Image.open(D+f'v01/{min(336,8+round(t*.62*24)):03d}.jpg').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT)
        w=1500+40*t;return crop(s,959-w/2,(H-w*9/16)*(.72-.10*t),w)
    def B():
        u=lin(3.4,10,t);w=1500-20*u;im=crop(img(P+'earth.png'),1024-w/2,(1-u)*112,w)
        q=ss(7.7,9.6,t)
        if q>0:im=Image.blend(im,crop(img(P+'space.png'),0,0,1920),q)
        cable(im,960,0,H,2.4)
        # 静止軌道の節点を通過
        x=t-6.35;y=540+x*150+(x**3)*22
        if -560<y<1700:
            n=min(140,max(1,round((t-3.4)*24)));s=staf(n,900);k=(1-ss(9.0,9.5,t));put(im,s,960-450,y-368,k)
        return im
    def C(im):
        u=ss(8.7,12.6,t);z=1.0-.58*u;w,h=round(1060*z),round(454*z);y=-520*(1-ss(8.6,10.6,t))+ (250-20*u)
        r=scaled(P+'ring.png',w//2*2,h//2*2) ;put(im,r,960-r.width/2,y)
        # ステーションより上に索を伸ばさない
        return y+h*.985
    if t<3.5:im=A()
    else:
        im=B()
        if t>8.6:
            q=ss(7.7,9.6,t);yb=C(im)
            u=ss(8.7,12.6,t);z=1920*(1+0*u);bg=crop(img(P+'space.png'),0,0,1920);bg=Image.blend(crop(img(P+'earth.png'),1024-740,0,1480),bg,q) if q<1 else bg
            top=max(0,int(yb));clean=bg.copy();z=1.0-.58*u;w,h=round(1060*z)//2*2,round(454*z)//2*2
            r=scaled(P+'ring.png',w,h);cable(clean,960,yb-4,H,2.4-.5*u);
            if t<9.5:
                x=t-6.35;y=540+x*150+(x**3)*22
                if y<1700:put(clean,staf(min(140,round((t-3.4)*24)),900),510,y-368,1-ss(9.0,9.5,t))
            put(clean,r,960-w/2,yb-h*.985);im=clean
        if t<4.3:im=Image.blend(A(),im,ss(3.5,4.3,t))
    a=ss(4.5,4.9,t)
    if a>0:
        text(im,'公式構想値・2012年',80,H-222,36,(214,222,229),a,'l',w=500,shadow=1.4)
        text(im,'全長96,000km',76,H-128,104,(255,255,255),a,'l',w=800,shadow=1.4)
    concept(im)
    f=ss(T-.38,T-.04,t);return Image.blend(im,Image.new('RGB',(W,H),(246,248,250)),f) if f>0 else im

def dark():return grad((13,19,28),(27,38,51))
def c05(t,i):
    im=dark().copy();cable(im,960,0,H,3.2,1,False,(176,186,195))
    q=ss(3.2,3.6,t)
    if q>0:
        text(im,'なぜ、工事に進めないのか',W/2,176,70,FG,q,w=700,shadow=0) if 0 else None
        L=layer('なぜ、工事に進めないのか',72,FG,700);w=L.width-80
        im.paste(grad((13,19,28),(27,38,51)).crop((int(960-w/2-30),118,int(960+w/2+30),236)),(int(960-w/2-30),118),Image.new('L',(int(960+w/2+30)-int(960-w/2-30),118),int(255*q)))
        text(im,'なぜ、工事に進めないのか',W/2,176,72,FG,q,w=700)
    for s,x,y,t0 in(('材料',500,430,5.3),('安全',1420,430,6.15),('制度',500,720,7.01),('経済性',1420,720,7.96)):
        a=ss(t0,t0+.35,t);sd=1 if x>960 else -1
        seg(im,(960+sd*8,y),(x-sd*230,y),(120,140,158),a,2,ss(t0-.1,t0+.4,t))
        d=ImageDraw.Draw(im)
        if a>0:d.ellipse((952,y-8,968,y+8),fill=tuple(int(20+(210-20)*a) for _ in range(3)))
        text(im,s,x,y,116,FG,a,w=800)
    for s,x,t0 in(('構想',660,10.23),('実測',960,10.74),('試算',1260,11.24)):
        a=ss(t0,t0+.3,t)
        if a>0:
            box(im,(x-110,914,x+110,990),(120,140,158),a,(20,29,40),1,6,2);text(im,s,x,952,44,(205,216,226),a,w=600)
    return im

def c06(t,i):
    s=img(P+'../s06.png')
    if t<5.1:
        w=2048-46*lin(0,5.1,t)*1;im=crop(s,(2048-w)*.55,(1152-w*9/16)*.6,w)
    else:
        w=2048/1.25-70*lin(5.1,DUR['06'],t);cx,cy=1390,800;im=crop(s,min(2048-w,cx-w/2),min(1152-w*9/16,cy-w*9/32),w)
    a=ss(7.4,7.75,t)
    if a>0:
        im.paste((10,14,20),(0,0),vign(330,.72).point(lambda v:int(v*a)))
        text(im,'2024年時点',80,H-196,42,(222,229,235),a,'l',w=600,shadow=1.5);text(im,'約15名体制で研究継続',78,H-112,84,(255,255,255),a,'l',w=800,shadow=1.5)
    concept(im,1,'再現イメージ')
    if i<9:im=Image.blend(c05(DUR['05']-.05,0),im,(i+1)/10)
    return im

@functools.lru_cache(None)
def bg7():
    t=np.linspace(0,1,H)[:,None,None];c=np.array([9,13,20])*(1-t)+np.array([24,37,52])*t+np.zeros((H,W,3));s=np.clip((np.arange(H)-930)/3,0,1)[:,None,None]
    c=c*(1-s)+np.array([30,62,84])*s;c+=np.random.default_rng(3).normal(0,1.1,(H,W))[...,None];return Image.fromarray(np.clip(c,0,255).astype('uint8'))
def c07(t,i):
    im=bg7().copy();X=960;YB=868;Y0=930;YT=196;YG=Y0-(Y0-YT)*36/96
    text(im,'公式構想値（2012年）｜模式図',80,92,42,(206,217,227),1,'l',w=600)
    g=ss(5.9,7.4,t);h=ss(9.7,11.0,t);y=YB-(YB-YG)*g-(YG-YT)*h
    if g>0:cable(im,X,y,YB+4,3.4,1,False,(196,205,212))
    p=scaled(P+'port.png',430,119);put(im,p,X-212,YB-4,ss(.2,.9,t))
    a=ss(2.2,2.6,t);k=ss(2.2,3.0,t)
    for sd in(1,-1):seg(im,(X,1010),(X+sd*210,1010),(200,212,222),a,2.5,k)
    if k>.98:
        for sd in(1,-1):seg(im,(X+sd*210,998),(X+sd*210,1022),(200,212,222),1,2.5)
    def lab(y,s,v,a,lx):
        seg(im,(lx,y),(1260,y),(120,140,158),a,2);text(im,s,1290,y-42 if v else y,46,(200,212,222),a,'l',w=600)
        if v:text(im,v,1287,y+28,84,FG,a,'l',w=800)
    lab(YB+50,'海上拠点','直径約400m',a,X+232)
    b=ss(7.1,7.5,t)
    if b>0:
        s=staf(60,230);put(im,s,X-115,YG-94,b);lab(YG,'静止軌道','約36,000km',b,X+130)
    c=ss(10.6,11.1,t)
    if c>0:
        r=scaled(P+'ring.png',330,141);put(im,r,X-165,YT-138,c);lab(YT-60,'終点（カウンターウェイト）','',c,X+185)
    # 左の高さ軸
    seg(im,(520,Y0),(520,YT),(92,110,128),1,2,g*.375+h*.625)
    for yy,aa in((Y0,ss(.4,1,t)),(YG,b),(YT,c)):seg(im,(504,yy),(536,yy),(150,166,180),aa,2.5)
    text(im,'海面',484,Y0,38,MU,ss(.4,1,t),'r',w=500)
    return im

@functools.lru_cache(None)
def mapim():
    S=2200;m=img(P+'map.png').convert('L').resize((S,S//2),Image.LANCZOS);o=np.zeros((H,W),np.float32);x0=(S-W)//2;y0=(S//2-H)//2
    o=np.asarray(m.crop((x0,y0,x0+W,y0+H))).astype(np.float32)[...,None]/255;o[1064-y0:]=1
    c=np.array([40,60,74])*(1-o)+np.array([92,108,116])*o;y=np.arange(H)-540
    c+=np.random.default_rng(3).normal(0,1,(H,W))[...,None];return Image.fromarray(np.clip(c,0,255).astype('uint8'))
@functools.lru_cache(None)
def band():
    y=np.arange(H)-540;b=np.exp(-(np.abs(y)/62)**4)[:,None]*np.ones((1,W))*105;return Image.fromarray(b.astype('uint8'))
def c08(t,i):
    q=ss(6.1,8.1,t)
    if q<1:
        w=1920-70*lin(0,8.1,t);im=mapim().copy();a=ss(.5,1.5,t)
        im.paste((150,196,208),(0,0),band().point(lambda v:int(v*a)));seg(im,(0,540),(W,540),(214,232,238),a*.9,2,1,22)
        text(im,'赤道',110,490,40,(226,236,241),a,w=600)
        g=ss(1.4,2.2,t)*(1-ss(5.1,6.1,t))*.36
        if g>0:
            p=scaled(P+'port.png',420,117);put(im,p,1010,484,g);cable(im,1010+207,150,490,2,g,False,(225,236,242))
        im=crop(im,(1920-w)/2,(1080-w*9/16)/2,w)
    if q>0:
        s=Image.open(D+f'sea/{min(250,1+round((t-6.1)*24)):04d}.jpg').convert('RGB');im=s if q>=1 else Image.blend(im,s,q)
    a=ss(3.9,4.25,t)
    if a>0:
        im.paste((8,14,22),(0,0),vign(360,.7).point(lambda v:int(v*a)))
        text(im,'構想イメージ',W/2,H-206,46,(222,231,238),a,w=600,shadow=1.5);text(im,'建設地点は未特定',W/2,H-116,92,(255,255,255),a,w=800,shadow=1.5)
    return im

def c09(t,i):
    im=grad((16,20,26),(30,35,43),4).copy();cable(im,960,H*(1-ss(0,2.2,t)),H,3.2,1,False,(176,186,195))
    N4=[('材料',470,300,5.26),('安全',1450,300,6.68),('管轄',470,780,8.03),('採算',1450,780,9.48)]
    R=(178,92);LC=(128,146,162);C=(960,540)
    def edge(p,q):
        dx,dy=q[0]-p[0],q[1]-p[1];s=min(R[0]/abs(dx) if dx else 9,R[1]/abs(dy) if dy else 9);return(p[0]+dx*s,p[1]+dy*s)
    pr=[(0,1),(1,3),(3,2),(2,0)]
    for k,(a,b) in enumerate(pr):
        A,B=N4[a][1:3],N4[b][1:3];p=ss(11.1+k*.22,11.9+k*.22,t);seg(im,edge(A,B),edge(B,A),(158,176,190),1 if p>0 else 0,2.2,p)
    for s,x,y,t0 in N4:
        a=ss(t0,t0+.35,t);
        if a<=0:continue
        seg(im,C,edge((x,y),C),LC,a,2.2,ss(t0-.05,t0+.5,t));box(im,(x-R[0],y-R[1],x+R[0],y+R[1]),LC,a,(24,30,38),1,6,2);text(im,s,x,y,112,FG,a,w=800)
    if t>5.2:
        d=ImageDraw.Draw(im);a=ss(5.2,5.5,t);v=int(40+170*a);d.ellipse((948,528,972,552),fill=(v,v+4,v+8))
    return im

@functools.lru_cache(None)
def warp10():
    r=np.random.default_rng(8);n=lambda k:np.asarray(Image.fromarray(r.normal(128,50,(k,k)).clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(np.float32)/64-2
    return n(5),n(9),n(5)
@functools.lru_cache(None)
def tilta():return np.asarray(img(P+'tilt.png')).astype(np.float32)
def c10(t,i):
    T=DUR['10'];u=ss(6.0,12.9,t);w=1440+120*ss(0,6,t)*1+100*u;k=w/W;y0=(2652-1560*9/16-8)*(1-u)+260*u
    if u<=0:y0=2652-w*9/16-8
    x0=1224-w*.5-90*(1-u);x0=min(x0,2048-w)
    s=tilta();n1,n2,n3=warp10();ys=y0+(np.arange(H)+.5)*k-.5;xs=x0+(np.arange(W)+.5)*k-.5
    yy=ys[:,None];cl=np.clip((yy-1790)/160,0,1)*np.clip((2430-yy)/120,0,1);se=np.clip((yy-2410)/60,0,1)
    bx=(xs[None]-1224)/300;by=(yy-2575)/75;ba=np.clip((np.maximum(np.abs(bx),np.abs(by))-1)*4,0,1)
    dx=cl*t*(1.6+.9*n1)+se*ba*(1.3*np.sin(yy*.55+t*2.1+n2*3));dy=cl*t*.7*n3+se*ba*(.9*np.sin(xs[None]*.12+yy*.4-t*1.7+n2*3))
    fx=np.clip(xs[None]+dx,0,2046.99);fy=np.clip(yy+dy,0,2650.99);ix=fx.astype(np.int32);iy=fy.astype(np.int32);ax=(fx-ix)[...,None].astype(np.float32);ay=(fy-iy)[...,None].astype(np.float32)
    o=(s[iy,ix]*(1-ax)+s[iy,ix+1]*ax)*(1-ay)+(s[iy+1,ix]*(1-ax)+s[iy+1,ix+1]*ax)*ay
    im=Image.fromarray(np.clip(o,0,255).astype('uint8'));cable(im,(1224-x0)/k,0,(2521-y0)/k,2.0)
    a=ss(4.05,4.45,t)*(1-ss(8.6,9.4,t))
    if a>0:
        im.paste((10,20,34),(0,0),blur10().point(lambda v:int(v*a)))
        text(im,'なぜ、',90,392,104,(255,255,255),a,'l',w=700,serif=1,shadow=1.3,track=4);text(im,'塔ではなく',90,540,104,(255,255,255),a,'l',w=700,serif=1,shadow=1.3,track=4);text(im,'糸なのか',90,688,104,(255,255,255),a,'l',w=700,serif=1,shadow=1.3,track=4)
    concept(im)
    f=ss(T-1.7,T-.25,t);return Image.blend(im,Image.new('RGB',(W,H)),f) if f>0 else im
@functools.lru_cache(None)
def blur10():
    y=(np.arange(H)[:,None]-540)/430;x=(np.arange(W)[None]-250)/720;return Image.fromarray((165*np.exp(-(x*x+y*y)**1.3)).astype('uint8'))
CUTS={k:globals()['c'+k] for k in DUR}
if __name__=='__main__':
    k=sys.argv[1]
    if sys.argv[2]=='sheet':
        ts=[float(x) for x in sys.argv[3].split(',')];sh=Image.new('RGB',(960*2,540*((len(ts)+1)//2)))
        for j,t in enumerate(ts):sh.paste(CUTS[k](t,round(t*24)).convert('RGB').resize((960,540),Image.LANCZOS),(960*(j%2),540*(j//2)))
        sh.save(D+f'sheet{k}.jpg',quality=88);sys.exit()
    a,b=int(sys.argv[2]),min(N[k],int(sys.argv[3]));p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','2','-preset','medium','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','24',D+f'out/{k}_{a:04d}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(CUTS[k](i/24,i).convert('RGB').tobytes())
    p.stdin.close();sys.exit(p.wait())
