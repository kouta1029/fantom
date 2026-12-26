# 3Dの連番に、泡・漂う粒・光のにじみ・深度計・題名・断面図を重ねて区間ごとのmp4にする
import sys,os,math,json,subprocess,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from path import cam,depth
W,H=1920,1080;Fo='C:/Windows/Fonts/';FG=(238,242,245);MU=(150,168,184);AC=(255,186,84);CY=(108,194,220);LN=(96,116,134)
TOT=960;T2,T3,TS=22.,26.,33.            # 暗転の始まり、夕方の海、断面図
V=json.load(open('voice.json',encoding='utf8'));AT={'0-2':22.7,'0-3a':28.9,'0-3b':32.65,'0-3c':37.1}
def ss(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
@functools.lru_cache(None)
def font(sz,w=700,serif=0):
    f=ImageFont.truetype(Fo+('NotoSerifJP-VF.ttf' if serif else 'NotoSansJP-VF.ttf'),sz);f.set_variation_by_axes([w]);return f
def text(im,s,x,y,sz,col,a=1,an='l',w=700,serif=0,shadow=0,track=0):
    if a<=.003:return
    f=font(sz,w,serif);adv=[f.getlength(c)+track for c in s];tw=sum(adv)-track;x0=x-(tw/2 if an=='m' else tw if an=='r' else 0);p=40;L=Image.new('L',(int(tw)+2*p,sz*2+2*p),0);d=ImageDraw.Draw(L);q=p+x0-math.floor(x0)
    for c,v in zip(s,adv):d.text((q,p+sz),c,font=f,fill=255,anchor='lm');q+=v
    o=(math.floor(x0)-p,int(y-sz-p))
    if shadow:im.paste((0,0,0),o,L.filter(ImageFilter.GaussianBlur(12)).point(lambda v:min(255,int(v*shadow*a))))
    im.paste(tuple(col),o,L.point(lambda v:int(v*a)))
def bloom(A,k,th):                       # 光のにじみ
    B=np.clip(A-th,0,None);I=Image.fromarray(np.clip(B*255,0,255).astype(np.uint8)).resize((480,270),Image.BOX);S=np.zeros_like(A)
    for r,g in((3,.5),(10,.32),(34,.30)):S+=np.asarray(I.filter(ImageFilter.GaussianBlur(r)).resize((W,H),Image.BICUBIC),np.float32)/255*g
    return A+S*k
_y,_x=np.mgrid[0:H,0:W].astype(np.float32);VG=1-.34*np.clip((((_x-W/2)/(W/2))**2+((_y-H/2)/(H/2))**2)/2,0,1)[...,None]**1.4
def grain(f):return np.random.default_rng(f).normal(0,.0075,(H,W,1)).astype(np.float32)
def basis(t):
    p,q,roll,lens=cam(t);p=np.array(p);d=np.array(q)-p;d/=np.linalg.norm(d);r=np.cross(d,(0,0,1.));r/=np.linalg.norm(r);u=np.cross(r,d);c,s=math.cos(roll),math.sin(roll);return p,r*c+u*s,u*c-r*s,d,lens/36*W
def proj(P,b):
    p,r,u,d,F=b;v=P-p;z=v@d;zz=np.maximum(z,.05);return W/2+F*(v@r)/zz,H/2-F*(v@u)/zz,z
_r=np.random.default_rng(8);SN=_r.random((5200,3));SZ=_r.lognormal(0,.5,5200)
def snow(t):                             # 水中を漂う粒。速く落ちると筋になる
    b0,b1=basis(max(0,t-(.30-.21*ss(10,11.5,t)*(1-ss(17,18.5,t)))/24)),basis(t);z=b1[0][2];sp=np.linalg.norm(b1[0]-b0[0]);k=ss(-1.5,-10,z)
    if k<=0:return None
    X=34.;P=(SN*X-b1[0])%X-X/2+b1[0]+np.array([0,0,0.]);x0,y0,z0=proj(P,b0);x1,y1,z1=proj(P,b1);dd=np.linalg.norm(P-b1[0],axis=1);ok=(z0>.8)&(z1>.8)&(x1>-60)&(x1<W+60)&(y1>-60)&(y1<H+60)&(dd<X/2)
    I=Image.new('L',(W,H),0);D=ImageDraw.Draw(I);dp=ss(-150,-700,z);fade=np.clip((dd-.8)/2,0,1)*np.clip(1-dd/(X/2),0,1)
    for i in np.nonzero(ok)[0]:
        ln=math.hypot(x1[i]-x0[i],y1[i]-y0[i]);w=max(1.,min(5,26*SZ[i]/dd[i]*.35));
        if ln>420:continue
        a=int(min(255,255*fade[i]*(.34+.30*dp)*min(1,(w+5)/(ln*.35+w+3))*min(1.6,SZ[i])));
        if a<4:continue
        if ln<2:D.ellipse((x1[i]-w/2,y1[i]-w/2,x1[i]+w/2,y1[i]+w/2),fill=max(a,0))
        else:D.line((x0[i],y0[i],x1[i],y1[i]),fill=a,width=max(1,round(w*.8)))
    return np.asarray(I.filter(ImageFilter.GaussianBlur(.9)),np.float32)[...,None]/255*np.array([.70,.88,1.],np.float32)*k
@functools.lru_cache(None)
def cloud(seed):                         # 泡の雲のもと
    r=np.random.default_rng(seed);A=np.zeros((H,W),np.float32);g=1.
    for n in(4,8,17,36,80,170):A+=np.asarray(Image.fromarray((r.random((n*9//16+2,n))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC),np.float32)/255*g;g*=.62
    A-=A.min();A/=A.max();return np.concatenate([A,A[::-1]])
_b=np.random.default_rng(21);NB=1500;BB=np.c_[_b.uniform(-1,1,NB),_b.uniform(-1.5,1.6,NB),_b.uniform(.35,7,NB),np.clip(_b.lognormal(-4.75,.55,NB),.003,.040),_b.uniform(.35,1.5,NB),_b.uniform(0,6.28,NB)]
TE=2.93
def bubbles(A,t):                        # 水へ落ちた瞬間の白い泡と、遠ざかる泡
    u=t-TE
    if u<-.10 or u>3.4:return A
    k=ss(-.10,.02,u)*(1-ss(.16,1.0,u))
    if k>0:
        n=np.roll(cloud(1),int(-u*900),0)[:H]*.6+np.roll(cloud(2),int(-u*1500),0)[:H]*.4;edge=1.05-k*1.0;m=np.clip((n-edge+.22)/.40,0,1)[...,None]*min(1,k*1.5);tone=np.array([.80,.93,.97],np.float32)*(.70+.50*n[...,None]);A=A*(1-m)+tone*m
    I=Image.new('L',(W,H),0);J=Image.new('L',(W,H),0);D=ImageDraw.Draw(I);E=ImageDraw.Draw(J);al=ss(0,.12,u)*(1-ss(.9,2.7,u))
    if al>0:
        for x,y,z,r,v,p in BB:
            z2=z+.25*u;yy=y-.6+u*v*(1.35-.25*u)+.02*z;xx=x*z2*1.02+.04*math.sin(u*7+p);F=1300;X=W/2+F*xx/z2;Y=H/2-F*(yy)/z2*.9+260/z2;q=F*r/z2
            if q<.8 or q>70 or X<-80 or X>W+80 or Y<-80 or Y>H+80:continue
            c=int(255*al*min(1,(.9 if z2>1. else .4)*(1.4-z2/7.5)));dr=E if q>16 else D;f2=1+.12*math.sin(u*11+p)
            if q<3:dr.ellipse((X-q,Y-q,X+q,Y+q),fill=c)
            else:dr.ellipse((X-q*f2,Y-q/f2,X+q*f2,Y+q/f2),outline=int(c*.55),width=max(1,int(q*.12)),fill=int(c*.14));dr.ellipse((X-q*.45,Y-q*.62,X-q*.08,Y-q*.28),fill=c)
        L=np.maximum(np.asarray(I.filter(ImageFilter.GaussianBlur(.7)),np.float32),np.asarray(J.filter(ImageFilter.GaussianBlur(3.2)),np.float32))[...,None]/255;A=A+(np.array([.88,.97,1.],np.float32)-A)*L*.85
    return A
def gauge(im,t,a=1,dv=None):             # 左端の深度計
    if a<=0:return
    sh=Image.fromarray(np.broadcast_to((np.clip(1-np.arange(460)/460,0,1)**1.3*150*a).astype(np.uint8),(H,460)));im.paste((0,0,0),(0,0),sh)   # 数字を読ませる影
    v=depth(t) if dv is None else dv;X=84;Y0,Y1=170,910;S=Image.new('L',(260*2,H*2),0);d=ImageDraw.Draw(S)
    d.line((X*2,Y0*2,X*2,Y1*2),fill=150,width=3)
    for m in range(0,3501,100):
        y=(Y0+(Y1-Y0)*m/3500)*2;big=m%500==0;d.line((X*2,y,(X+(20 if big else 10))*2,y),fill=215 if big else 130,width=4 if big else 3)
    y=(Y0+(Y1-Y0)*v/3500)*2;d.line((X*2,Y0*2,X*2,y),fill=255,width=7);d.polygon([((X-6)*2,y),((X-24)*2,y-20),((X-24)*2,y+20)],fill=255);S=S.resize((260,H),Image.LANCZOS)
    im.paste((0,0,0),(0,0),S.filter(ImageFilter.GaussianBlur(6)).point(lambda q:int(q*.55*a)));im.paste(FG,(0,0),S.point(lambda q:int(q*a)))
    s=f'{v:,}';yy=y/2;text(im,s,X+38,yy,60,FG,a,'l',w=600,shadow=.9);f=font(60,600);text(im,'m',X+38+f.getlength(s)+10,yy+9,34,FG,a,'l',w=500,shadow=.9)
def seq(part,n):
    p=f'{SEQ}/{part}/{n:04d}.jpg'
    return np.asarray(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),np.float32)/255
# ── 断面図(縦横とも同じ縮尺: 1m=0.2px)
PX=.2;SY=196;BX=1290
def section(t):                          # t: 図に入ってからの秒
    Q=2;im=Image.new('RGB',(W,H));g=np.linspace(0,1,H)[:,None];c0,c1=np.array([14,58,88]),np.array([5,11,20]);k=np.clip((np.arange(H)-SY)/(H-SY),0,1)[:,None]**.55;A=(c0*(1-k)+c1*k);A[:SY]=(22,30,42);im=Image.fromarray(np.broadcast_to(A[:,None],(H,W,3)).astype(np.uint8));L=Image.new('RGBA',(W*Q,H*Q),(0,0,0,0));d=ImageDraw.Draw(L)
    ln=lambda P,c,w,a=255:d.line([(x*Q,y*Q) for x,y in P],fill=(*c,int(a)),width=int(w*Q),joint='curve');yb=SY+3500*PX;a=ss(0,.35,t)*255
    ln([(x,SY+3*math.sin(x/26+t*1.6)+1.6*math.sin(x/11-t*2.3)) for x in range(-8,W+8,4)],(150,215,238),3,a)
    G=[(x,yb+7*math.sin(x/83)+4*math.sin(x/31+1)) for x in range(-8,W+8,6)];d.polygon([(x*Q,y*Q) for x,y in G]+[(W*Q,H*Q),(0,H*Q)],fill=(38,40,42,int(a)));ln(G,(150,150,142),3,a)
    for m in(1000,2000,3000):
        for x in range(0,W,26):ln([(x,SY+m*PX),(x+9,SY+m*PX)],LN,1.3,a*.55)
    cy=SY+262*PX;R=50;hl=ss(3.0,3.6,t);n=260;P=[(BX+60*math.sin(2*math.pi*8*i/n/1.),cy+R+(yb-cy-R)*i/n) for i in range(0)]
    for i in range(900):
        u=i/900;v=(i+1)/900;q=2*math.pi*8*u+.6;q2=2*math.pi*8*v+.6;front=math.sin(q)>0;ra=12+48*min(1,u*14);ln([(BX+ra*math.cos(q),cy+R+(yb-cy-R-6)*u+5*math.sin(q)),(BX+ra*math.cos(q2),cy+R+(yb-cy-R-6)*v+5*math.sin(q2))],(196,214,224) if front else (92,116,134),3.2 if front else 2,a)
    for s in(-1,1):ln([(BX+s*150-14,yb-4),(BX+s*150-14,yb-17),(BX+s*150+14,yb-17),(BX+s*150+14,yb-4)],(196,214,224),3,a)
    ln([(BX-136,yb-9),(BX+136,yb-9)],(140,160,174),2,a)
    col=tuple(int(x+(y-x)*hl) for x,y in zip((196,214,224),AC));d.ellipse([(BX-R)*Q,(cy-R)*Q,(BX+R)*Q,(cy+R)*Q],fill=(*tuple(int(x*.32) for x in col),int(a)),outline=(*col,int(a)),width=4*Q)
    for z in(-30,-10,10,30):                # 三角の骨組み
        h=math.sqrt(R*R-z*z);ln([(BX-h,cy+z),(BX+h,cy+z)],col,1.4,a*.8)
    for s in(-1,1):
        for o in(-60,-36,-12,12,36,60):
            pts=[(BX+o+s*y*.58,cy+y) for y in np.linspace(-R,R,50) if (o+s*y*.58)**2+y*y<R*R]
            if len(pts)>1:ln([pts[0],pts[-1]],col,1.4,a*.8)
    ln([(BX,cy-40),(BX,cy+42)],col,5,a)
    pt=min(1,ss(1.75,3.15,t));ya=(yb-12)+(cy-(yb-12))*pt;xa=BX+(175-105*pt if 0 else 0)+ (178+(66-178)*pt);aa=ss(.25,.6,t)*255      # 海底を指した矢印が上がる
    d.polygon([(xa*Q,ya*Q),((xa+40)*Q,(ya-24)*Q),((xa+40)*Q,(ya+24)*Q)],fill=(*AC,int(aa)));ln([(xa+38,ya),(xa+150,ya)],AC,11,aa)
    if pt>0.02:
        for y in np.arange(ya+34,yb-20,20):ln([(xa+110,y),(xa+110,y+8)],AC,3,aa*.5)
    if hl>0 and t<5.2:
        for j in(0,.45):
            q=(t-3.15-j)/1.0
            if 0<q<1:e=R+6+46*q;d.ellipse([(BX-e)*Q,(cy-e)*Q,(BX+e)*Q,(cy+e)*Q],outline=(*AC,int(190*(1-q))),width=3*Q)
    im.paste(L.resize((W,H),Image.LANCZOS).convert('RGB'),(0,0),L.resize((W,H),Image.LANCZOS).getchannel('A'))
    b=ss(0,.35,t)
    for m,s in((0,'海面 0m'),(1000,'1,000m'),(2000,'2,000m'),(3000,'3,000m'),(3500,'海底 3,500m')):text(im,s,W-70,SY+m*PX-26 if m!=3500 else yb+42,34 if m in(0,3500) else 28,FG if m in(0,3500) else MU,b,'r',w=600)
    z=ss(.25,.7,t)*(1-ss(1.7,2.0,t));w=ss(2.95,3.35,t);
    q=ss(AT['0-3c']-TS-.05,AT['0-3c']-TS+.35,t);text(im,'なぜ、海面に?',120,540,96,FG,q,'l',w=700,serif=1,shadow=.8,track=2);ImageDraw.Draw(im);return im
def frame(f):
    t=f/24
    if t<T3:
        A=seq('desc',f) if f<594 else None;z=-cam(t)[0][2];off=ss(24.55,24.75,t)
        if t>=24.75:A=np.zeros((H,W,3),np.float32)
        else:
            A=bloom(A,.55 if z<0 else .7+.5*ss(300,900,z),.80 if z<0 else .62-.27*ss(100,900,z))
            s=snow(t)
            if s is not None:lit=1-ss(22.3,23.6,t);A=A+s*(.55 if z<500 else .75)*lit
            A=bubbles(A,t)
            if z>2800:A=A*np.array([.93,1.,1.04],np.float32)
            A=A*VG*(1-off)+grain(f)*(1-off)
        im=Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8));gauge(im,t)
        return im
    if t<TS:
        u=t-T3;A=bloom(seq('dusk',int(round(u*24))),.7,.62);A=A*VG+grain(f);a=ss(2.6,3.3,u);A=A*(1-.38*a);im=Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8))
        if u<2.9:gauge(im,t,1-ss(2.2,2.7,u),0)
        text(im,'深海都市',960,400,64,FG,a,'m',w=600,serif=1,shadow=1.1,track=22);text(im,'オーシャンスパイラル',960,540,138,FG,ss(2.9,3.7,u),'m',w=700,serif=1,shadow=1.2,track=4);return im
    return section(t-TS)
SEQ='seq'
if __name__=='__main__':
    if sys.argv[1]=='still':
        SEQ=sys.argv[2];os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[4:]):frame(f).save(f'{sys.argv[3]}/{f:04d}.jpg',quality=94)
        sys.exit()
    a,b=int(sys.argv[1]),min(TOT,int(sys.argv[2]));os.makedirs('out/tmp',exist_ok=True)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','3','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','24',f'out/tmp/{a:04d}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b):p.stdin.write(frame(f).tobytes())
    p.stdin.close();r=p.wait();r or os.replace(f'out/tmp/{a:04d}.mp4',f'out/{a:04d}.mp4');sys.exit(r)
