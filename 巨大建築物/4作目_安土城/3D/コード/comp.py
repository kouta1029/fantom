"""予告編を描いて合わせる。 python3 comp.py 絵の名前[,..] 出力フォルダ [確かめるコマ,..]"""
import sys,os,glob,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from sheet import rdm
from flame import *
import edl
W,H=1280,720;X,Y=np.meshgrid(np.arange(W,dtype=F),np.arange(H,dtype=F));R=__import__('os').environ.get('RD','r/')
cv2.setNumThreads(2)
def bl(f,s,q=4): return cv2.resize(cv2.GaussianBlur(cv2.resize(f,(f.shape[1]//q,f.shape[0]//q),interpolation=cv2.INTER_AREA),(0,0),s/q),(f.shape[1],f.shape[0]))
def fbm(seed,sx,sy,w=W,h=H):
    q=np.random.default_rng(seed);o=0
    for i in range(6): n=q.random((max(4,int(sy*2**i)),max(4,int(sx*2**i)))).astype(F);o=o+cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)*.55**i
    return (o-o.min())/(o.max()-o.min())
def grade(I,f,exp=1.05,con=.12,sat=1.12,vig=.42,gr=.017,tint=(0,0,0)):
    I=np.clip(np.nan_to_num(I),0,60);I=I+bl(np.clip(I-.8,0,6),14)*.30+bl(np.clip(I-1.,0,6),60,8)*.18
    v=1-vig*(((X[:1]-W/2)/W)**2+((Y[:,:1]-H/2)/H)**2)*2;I=1-np.exp(-I*exp*v[...,None]);I=np.clip(I,0,1)**(1/2.2)
    l=I@np.array([.21,.72,.07],F);I=l[...,None]+(I-l[...,None])*sat;I=I+(I-.5)*con*(1-(2*I-1)**2)+(1-l[...,None])**2*np.array(tint,F)
    n=cv2.GaussianBlur(np.random.default_rng(f).normal(0,1,(H,W)).astype(F),(0,0),.6);return np.clip(I+n[...,None]*gr,0,1)
class Still:
    """静止した絵に、奥行きのずれと寄りを付ける"""
    def __init__(s,k,z=(1.,1.06),pan=(0,0),par=0.,crop=(.5,.5,1.),pre=None):
        s.a,s.d=rdm(f'{R}{k}_000.exr');s.d=np.clip(s.d,0,1e5);s.z,s.pan,s.crop=z,pan,crop
        if pre: s.a=pre(s.a,s.d)
        near=np.percentile(s.d,8);p=np.clip(near/np.maximum(s.d,1e-3),0,1.3);s.p=cv2.GaussianBlur(cv2.dilate(p.astype(F),np.ones((5,5))),(0,0),2.2);s.par=par;s.h,s.w=s.d.shape
    def xy(s,u):
        z=(s.z[0]+(s.z[1]-s.z[0])*u);cx,cy,cw=s.crop;w=s.w*cw/z/1.10;h=w*H/W;return s.w*cx+(X-W/2)/W*w,s.h*cy+(Y-H/2)/H*h
    def __call__(s,u):
        x,y=s.xy(u);p=cv2.remap(s.p,x,y,1);k=(u-.5);x=x+p*s.pan[0]*k*s.w*.01+(x-s.w/2)*p*s.par*k*-.1;y=y+p*s.pan[1]*k*s.h*.01+(y-s.h/2)*p*s.par*k*-.1
        s.D=cv2.remap(s.d,x,y,0);return cv2.remap(s.a,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
CAMZ=dict(np.load('cams.npz')) if os.path.exists('cams.npz') else {}   # camd.py が書く
class Seq:
    """1コマおきに描いた3Dの間を、動きを読んで埋める"""
    def __init__(s,k,st=2): s.k=k;s.c={};s.st=st
    def g(s,i):
        if i not in s.c:
            n_=[int(q[-7:-4]) for q in glob.glob(f'{R}{s.k}_*.exr')];j=max(min(n_),min(i,max(n_)))
            s.c[i]=rdm(f'{R}{s.k}_{j:03d}.exr');[s.c.pop(q) for q in list(s.c) if q<i-17]
        return s.c[i]
    def __call__(s,f):
        if 'n' not in s.__dict__: s.n=sorted(int(q[-7:-4]) for q in glob.glob(f'{R}{s.k}_*.exr'))   # コマの間隔はそろっていなくてよい
        f=max(s.n[0],min(f,s.n[-1]));i=int(np.searchsorted(s.n,f,'right'))-1;b0=s.n[i];a,s.D=s.g(b0)
        if f==b0: return a
        u=(f-b0)/(s.n[i+1]-b0);b,zb=s.g(s.n[i+1])
        if a is b: return a
        if s.k in CAMZ: return s.utusu(f,u,a,s.D,b0,b,zb,s.n[i+1])
        if s.__dict__.get('w')!=b0: t=lambda x:(np.clip(1-np.exp(-x.mean(2)*1.5),0,1)**.45*255).astype(np.uint8);o=cv2.DISOpticalFlow_create(2);A,B=t(a),t(b);s.pq=o.calc(A,B,None),o.calc(B,A,None);s.w=b0
        p,q=s.pq;R_=cv2.BORDER_REPLICATE;A=cv2.remap(a,X-p[...,0]*u,Y-p[...,1]*u,1,borderMode=R_);B=cv2.remap(b,X-q[...,0]*(1-u),Y-q[...,1]*(1-u),1,borderMode=R_)
        t=lambda x:np.clip(1-np.exp(-x.max(2)*1.5),0,1)**.45   # 2枚が食い違う所は、半透明に重ねずに近い方だけを使う
        k=np.clip((cv2.GaussianBlur(np.abs(t(A)-t(B)),(0,0),1.5)-.05)/.07,0,1)[...,None];w=u*(1-k)+np.clip((u-.5)*12+.5,0,1)*k;return (1-w)*A+w*B
    def utusu(s,f,u,a,za,fa,b,zb,fb):
        """カメラだけが動く絵。前後2枚を奥行きどおりに置き直して、間のコマの視点から見る"""
        T=CAMZ[s.k];g=lambda q:T[int(q)] if q==int(q) else T[int(q)]*(1-q%1)+T[int(q)+1]*(q%1);c=g(f);h,w=za.shape
        x,y=np.meshgrid(np.arange(w,dtype=F),np.arange(h,dtype=F));P=lambda c:(c[:3],c[3:12].reshape(3,3),c[12]/36*w);o,R_,fl=P(c);dx=((x-w/2+.5)/fl).astype(F);dy=(-(y-h/2+.5)/fl).astype(F);out=[]
        for I,Z,q in((a,za,fa),(b,zb,fb)):
            Z=np.minimum(Z,5e4).astype(F);o2,R2,f2=P(g(q));M_=(R2.T@R_).astype(F);t_=(R2.T@(o-o2)).astype(F)
            sx=((x-w/2+.5)/f2).astype(F);sy=(-(y-h/2+.5)/f2).astype(F);B_=(R_.T@R2).astype(F);b_=(R_.T@(o2-o)).astype(F);v=[B_[r,0]*sx*Z+B_[r,1]*sy*Z-B_[r,2]*Z+b_[r] for r in range(3)];zz=np.maximum(-v[2],1e-3);xi=np.rint(v[0]/zz*fl+w/2-.5).astype(np.int64);yi=np.rint(-v[1]/zz*fl+h/2-.5).astype(np.int64)
            g_=(xi>=0)&(xi<w)&(yi>=0)&(yi<h)&(v[2]<-.02);d=np.full(h*w,1e9,F);np.minimum.at(d,(yi*w+xi)[g_],zz[g_]);d=d.reshape(h,w)   # まず奥行きを新しい視点へ置く
            for _ in range(8):
                hole=d>1e8
                if not hole.any(): break
                d=np.where(hole,cv2.erode(d,np.ones((3,3),np.uint8)),d)
            d=np.where(d>1e8,Z,d);md=cv2.medianBlur(d,3);d=np.where(d>md*1.03,md,d).astype(F);d0=d
            for it in range(3):   # 奥行きを何度か当て直して、同じ物の点を探す
                v=[M_[r,0]*dx*d+M_[r,1]*dy*d-M_[r,2]*d+t_[r] for r in range(3)];zz=np.maximum(-v[2],1e-3);X2=(v[0]/zz*f2+w/2-.5).astype(F);Y2=(-v[1]/zz*f2+h/2-.5).astype(F);m=cv2.remap(Z,X2,Y2,0,borderMode=cv2.BORDER_REPLICATE);e=np.abs(m-zz)/zz
                if it<2: d=np.where(np.abs(m/zz-1)<.03,d*(m/zz),d).astype(F)
            ok=np.exp(-(e/.02)**2)*((X2>-1)&(X2<w)&(Y2>-1)&(Y2<h));out.append((cv2.remap(I,X2,Y2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),np.maximum(ok,1e-3).astype(F),d))
        (A,p,da),(B,q,db)=out;p=cv2.GaussianBlur(p,(0,0),.8)*(1-u);q=cv2.GaussianBlur(q,(0,0),.8)*u;s.D=np.where(p>q,da,db);return np.maximum(((A*p[...,None]+B*q[...,None])/(p+q)[...,None]),0).astype(F)
def flames(w,h,pts,pre,seed=1,cool=.03,sub=1,dt=.75,conf=.08,buoy=.9):
    """pts: (x,y,rx,ry,強さ)。前もって燃やしてから1コマずつ返す"""
    q=Fire(w,h,seed,buoy=buoy,cool=cool,conf=conf);n1,n2=q.noise(10),q.noise(6);i=0;x,y=q.X,q.Y;S=np.zeros((h,w),F)
    for a,b,rx,ry,k in pts: S=np.maximum(S,k*np.exp(-(((x-a)/rx)**2+((y-b)/ry)**2)))
    while True:
        m=np.clip(.75+.55*np.roll(n1,-i*7,0)+.4*np.roll(n2,-i*5,0),0,1.3)
        for _ in range(sub): q.step(S*m*(.9+.15*np.sin(i*.7)),dt)
        if i>=pre: yield q.T,q.S
        i+=1
def addfire(I,T,S,x0,y0,k=1.,sm=1.,gl=.08,scale=1.):
    h,w=int(T.shape[0]*scale),int(T.shape[1]*scale);T=cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC);S=cv2.resize(S,(w,h));t=np.zeros((H,W),F);s=t.copy()
    a,b,c,d=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h);S=cv2.GaussianBlur(S,(0,0),5);yf=np.clip(np.arange(h)/(h*.28),0,1)[:,None]*np.clip(np.minimum(np.arange(w),w-1-np.arange(w))/(w*.12),0,1)[None];S=S*yf;T=T*np.clip(yf*2,0,1);t[b:d,a:c]=T[b-y0:d-y0,a-x0:c-x0];s[b:d,a:c]=S[b-y0:d-y0,a-x0:c-x0]
    C=color(t);hl=bl(C,40,4);o=(1-np.exp(-np.clip(s-.03,0,None)*2*sm))[...,None];I=I*(1-.85*o)+(hl*np.array([.2,.15,.12],F)+.012)*o;A=np.clip(t*1.7,0,1)[...,None]*.8;return I*(1-A)+C*.95*k+(hl+bl(C,110,8))*gl*k
class Emb:
    def __init__(s,n,seed,box=(0,W,0,H),v=(.3,-3.),sz=1.): r=s.r=np.random.default_rng(seed);s.p=np.column_stack([r.uniform(box[0],box[1],n),r.uniform(box[2],box[3],n),r.normal(v[0],1,n),r.normal(v[1],1.2,n),r.uniform(.05,1,n)**2*4,r.uniform(0,6.3,n)]);s.sz=sz
    def draw(s,I,f):
        e=np.zeros((H,W,3),F)
        for x,y,a,b,k,q in s.p:
            t=f*1.;px=(x+a*t+6*np.sin(t*.21+q))%W;py=(y+b*t+4*np.sin(t*.17+q*2))%H;k*=.6+.4*np.sin(t*.5+q);cv2.line(e,(int(px*8),int(py*8)),(int((px-a-.6*np.cos(t*.21+q))*8),int((py-b)*8)),(k*1.3,k*.5,k*.1),max(1,int(s.sz)),cv2.LINE_AA,3)
        return I+e+cv2.GaussianBlur(e,(0,0),2.2)*1.2
def snow(I,f,n=420,seed=2,k=.8):
    r=np.random.default_rng(seed);e=np.zeros((H,W),F)
    for i in range(n):
        z=r.uniform(.25,1.)**1.6;x,y,q=r.uniform(0,W),r.uniform(0,H),r.uniform(0,6.3);py=(y+f*(2.2+7*z))%(H+40)-20;px=(x-f*(.8+2.4*z)+12*z*np.sin(f*.09+q))%W;cv2.circle(e,(int(px*8),int(py*8)),int((.8+3.6*z**2)*8),float(k*(1-.55*z)),-1,cv2.LINE_AA,3)
    e=cv2.GaussianBlur(e,(0,0),1.1)[...,None];return I*(1-e*.75)+e*.95
def fog(I,D,near,far,col,m=.9): a=(np.clip((np.minimum(D,far*3)-near)/(far-near),0,1)**.8*m)[...,None];return I*(1-a)+np.array(col,F)*a
import functools
@functools.lru_cache(None)
def font(s,n='ShipporiMincho-ExtraBold'): return ImageFont.truetype(f'fnt/{n}.ttf',s)
def textlayer(t,s,x,y):
    im=Image.new('L',(W,H),0);ImageDraw.Draw(im).text((x*W,y*H),t,255,font=font(s),anchor='mm');return np.asarray(im).astype(F)/255
def put(I,t,s,x,y,u,left,col=(1,.975,.93)):
    """I:0-1 の絵。出てから u コマ、消えるまで left コマ"""
    a=min(1,(u+1)/4)*min(1,(left)/3);z=1+.05*np.exp(-u/3.)+.0006*u;m=textlayer(t,s,x,y);M_=cv2.getRotationMatrix2D((x*W,y*H),0,z);m=cv2.warpAffine(m,M_,(W,H),flags=cv2.INTER_CUBIC);sh=np.clip(bl(m,16,2)*1.5+cv2.GaussianBlur(m,(0,0),4)*.6,0,1)*.72
    I=I*(1-sh[...,None]*a);m=np.clip(m,0,1)[...,None]*a;return I*(1-m)+np.array(col,F)*m
def small(I,t,a=.9): 
    im=Image.new('L',(W,H),0);ImageDraw.Draw(im).text((W-28,H-22),t,255,font=font(34),anchor='rb');m=np.asarray(im).astype(F)/255;s=np.clip(bl(m,8,2)*1.8,0,1)*.6;I=I*(1-s[...,None]);return I*(1-m[...,None]*a)+m[...,None]*a*.95
def paper():
    """古い紙と墨の字（内容は読ませない、雰囲気だけの絵）"""
    w,h=1900,1200;n=fbm(3,7,5,w,h);r=np.random.default_rng(1);g=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(F),(0,0),1.)*.035+cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(F),(0,0),sigmaX=14,sigmaY=.8)*.10;c=np.array([.56,.42,.25],F)*(.72+.45*n+g)[...,None]
    s='城火人夜山門風兵者共其時所由承候無之事天主焼失仕何方不知申上月日家中留守退参'
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);B=[]
    for i in range(17):
        x=w-110-i*106;y=90+r.uniform(-14,20)
        while y<h-120:
            t=s[r.integers(len(s))];z=int(r.uniform(60,84));d.text((x+r.uniform(-7,7),y),t,int(r.uniform(150,255)),font=font(z,'YujiSyuku-Regular'),anchor='mt');y+=z*.98
            if r.random()<.05: break
        B.append(x)
    k=np.asarray(im).astype(F)/255;k=cv2.GaussianBlur(k,(0,0),.9);k=np.clip(k*(.65+.75*fbm(8,60,40,w,h)),0,1);return c*(1-.93*k[...,None])+.012*k[...,None],B
def shot(k,N):
    """k: 絵。1コマずつ (0〜1の絵) を返す"""
    if k=='1a':
        S=Still('1a',(1.,1.10),par=.0,crop=(.47,.42,.88));m=fbm(5,5,3,W*2,H)
        for f in range(N):
            I=S(f/N);yy=Y/H;n=m[:,int(f*1.6):int(f*1.6)+W];I=fog(I,S.D,700,2600,(.86,.60,.44),.55);b=np.exp(-((yy-.66)/.10)**2)*(.35+.75*n)+.5*np.exp(-((yy-.50)/.06)**2)*np.clip(n*1.6-.55,0,1);b=np.clip(b,0,.93)[...,None];I=I*(1-b)+np.array([.92,.70,.55],F)*b;I=I+np.clip(yy-.7,0,1)[...,None]*np.array([.55,.40,.30],F);s=np.exp(-(((X-W*.96)/520)**2+((Y-H*.36)/300)**2))[...,None]*np.array([.75,.40,.16],F);yield grade((I*.9+s)*np.array([1.04,.93,.80],F),f,.88,.42,1.2)
    elif k=='1b':
        S=Still('1b',(1.04,1.24),pan=(-1.2,0),crop=(.5,.44,.95));c=fbm(6,4,3)
        for f in range(N):
            u=1-(1-f/N)**2.2;I=S(u);sk=(S.D>5e3).astype(F)[...,None];sk=cv2.GaussianBlur(sk,(0,0),.8)[...,None];I=I*(1+sk*(c[...,None]*.6-.35));fl=np.exp(-(((X-W*(.34+.3*f/N))/90)**2+((Y-H*.36)/420)**2))[...,None];go=np.clip((I[...,1:2]-I[...,:1]*.38)/(I[...,:1]*.15+1e-3),0,1)*np.clip((I[...,:1]-I[...,2:]*2.6)/(I[...,:1]*.3+1e-3),0,1)*(1-sk);I=np.minimum(I,2.5)*(1+go*.5)+go*I[...,:1]*fl*np.array([2.2,1.35,.45],F);yield grade(I,f,.82,.24,1.18)
    elif k=='2a':
        S=Still('2a',(1.,1.16),par=.9)
        for f in range(N): I=S(f/N);yield grade(I*2.6*(.93+.07*np.sin(f*.8)),f,1.1,.18,1.1)
    elif k=='2b':
        S=Still('2b',(1.12,1.0),pan=(2.5,0),par=-.6)
        for f in range(N): I=S(f/N);yield grade(I*np.array([1.12,.95,.88],F),f,.95,.24,1.22)
    elif k in('3a','7a','7b','8a','8b','9b','12b'):
        S=Seq(k,4 if k=='7b' else 1 if k in('8a','8b','9b','12b') else 2);E=Emb(26,4,v=(.2,-.4))
        for f in range(N):
            I=S(int(f*.56) if k=='9b' else f);g=dict(exp=1.05,con=.2)
            if k=='3a': I=I*.62
            if k=='7a': z=1.02+.05*f/N;I=cv2.remap(I,W/2+(X-W/2)/z,H*.5+(Y-H*.5)/z,cv2.INTER_CUBIC);I=fog(I,cv2.GaussianBlur(np.minimum(S.D,40),(0,0),7),6,34,(.60,.64,.72),.42);I=snow(I,f,380);g=dict(exp=1.0,con=.28,sat=.95)
            if k=='7b': z=1.02+.06*f/N;I=fog(I,S.D,10,42,(.78,.83,.92),.8);I=snow(I,f,560,5);I=cv2.remap(I,W/2+(X-W/2)/z,H*.55+(Y-H*.55)/z,1);g=dict(exp=.92,con=.26,sat=1.)
            if k=='8b': z=1.30+.06*f/N;I=cv2.remap(I,W*.53+(X-W*.53)/z,H*.46+(Y-H*.46)/z,cv2.INTER_CUBIC)*.72;I=I*(.12+.95*np.exp(-(((X-W*.56)/390)**2+((Y-H*.48)/235)**2)))[...,None]
            if k=='9b': I=I*1.7*(1-.25*np.clip((f/N-.6)/.4,0,1))
            if k=='12b': I=I*(.85+.2*np.sin(f*1.9)*np.sin(f*.83))*.8
            yield grade(I,f,**g)
    elif k=='3b':
        S=Still('3b',(1.,1.12),par=.8)
        for f in range(N): yield grade(S(f/N)*.60*(1-.62*np.clip((Y/H-.62)/.22,0,1))[...,None],f,1.05,.2)
    elif k=='4a':
        S=Still('4a',(1.0,1.037),crop=(.5,.5,1.03));c=fbm(9,10,4,W*2)
        for f in range(N): I=S(f/N);sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),.8)[...,None];cl=c[:,int(f*.5):int(f*.5)+W][...,None];I=I*(1+sk*(cl*1.1-.55));yield grade(I,f,.80,.28,1.12)
    elif k=='4b':
        v=cv2.VideoCapture('o/fire_ch2.mp4');v.set(cv2.CAP_PROP_POS_FRAMES,174)
        for f in range(N): yield v.read()[1][...,::-1].astype(F)/255
    elif k in('5a','5b'):
        E=Emb(60,3,(300,980,0,500),(.8,-2.),1)
        S=Still('5z',(1.03,1.09)) if k=='5a' else Still('5',(1.32,1.0),crop=(.5,.47,.98));T=top5(k);g=None
        ds=150 if k=='5a' else 41   # 天主の高さの目安(px)
        G=flames(640,620,[(320+a*96,560-b*150,30,24,1.1) for a,b in((-1.5,.05),(-.8,.1),(0,.15),(.8,.1),(1.5,.05),(-1.05,.65),(-.3,.8),(.5,.75),(1.05,.62),(-.45,1.3),(.4,1.3),(0,1.8))],90,3,cool=.022)
        for f in range(N):
            u=f/N;I=S(u);x,y=S.xy(u);w=np.argmin(np.abs(x[0]-T[0]*S.w));h=np.argmin(np.abs(y[:,0]-T[1]*S.h));zz=(S.z[0]+(S.z[1]-S.z[0])*u);sc=T[2]*zz;t,sm=next(G)
            I=fog(I,S.D,900,4200,(.020,.020,.032),.25);sk=np.exp(-(((X-w)/(1500*sc))**2+((Y-h+260*sc)/(900*sc))**2))[...,None]*np.array([.115,.030,.007],F);I=I+sk*(.9+.1*np.sin(f*.9));I=addfire(I,t,sm,int(w-320*sc),int(h-560*sc),1.,.7,.05 if k=='5a' else .035,sc)
            if k=='5a': I=E.draw(I,f)
            yield grade(I,f,1.15,.16,1.1)
    elif k=='6a':
        S=Still('6a',(1.,1.17),par=1.,pan=(0,0));m=fbm(7,4,3,W*2,H);E=Emb(46,8,v=(1.2,-1.),sz=1)
        for f in range(N): I=S(1-(1-f/N)**1.8);n=np.clip(m[:,int(f*2.2):int(f*2.2)+W]*1.7-.55,0,1);I=fog(I*np.array([1.55,1.32,1.18],F),S.D,5,34,(.22,.175,.155),.62);b=(n*np.clip(1.25-Y/H*1.2,0,1)*.6)[...,None];I=I*(1-b)+np.array([.21,.17,.155],F)*b;yield grade(E.draw(I,f),f,1.,.3,.95)
    elif k=='6q':
        E=Emb(38,12,v=(.5,-1.6));n=fbm(2,3,2)
        for f in range(N): I=np.dstack([.005+.030*n**3,.003+.010*n**3,.002+.004*n**3]).astype(F);yield grade(E.draw(I,f),f,1.1,.1)
    elif k=='9a':
        S=Still('9a',(1.0,1.12),pan=(0,0),crop=(.5,.46,.98));c=fbm(3,8,5,W*2)
        for f in range(N):
            I=S(f/N);sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),.8)[...,None];I=I*(1+sk*(c[:,int(f*.7):int(f*.7)+W][...,None]*1.0-.5));t=2.0*np.sin(f*.07);wv=(Y>H*.66)*np.clip((Y-H*.66)/160,0,1);dx=wv*3.*np.sin(Y*.16+f*.22+X*.01);I=cv2.remap(I,X+dx.astype(F),Y+(wv*1.6*np.sin(X*.05+f*.25)).astype(F),1,borderMode=cv2.BORDER_REFLECT);yield grade(I,f,.80,.28,1.1)
    elif k=='10a':
        S=Still('10a',(1.0,1.10),crop=(.5,.55,.86));G=flames(W//2,H//2,[(60+i*58,H//2-4,42,16,1.) for i in range(10)],70,5,cool=.020);al=None
        for f in range(N):
            I=S(f/N);t,sm=next(G);T=cv2.GaussianBlur(cv2.resize(t,(W,H)),(0,0),7);C=color(T)*.75+bl(color(T),60,8)*.25;hz=.62*H;m=1/(1+np.exp(np.clip((Y-hz)/3,-40,40)))[...,None];up=np.clip((Y-(hz-H))/H*H,0,H-1).astype(F);C1=cv2.remap(C,X,np.clip(Y+(H-hz),0,H-1).astype(F),1);C2=cv2.remap(C,X,np.clip(H-(Y-hz)*1.15,0,H-1).astype(F),1);bg=C1*m+C2*(1-m)*.22;fg=(S.D<9.).astype(F);fg=cv2.GaussianBlur(fg,(0,0),.9)*(Y<H*.93);lum=I.mean(2);fig=np.clip((.12-lum)/.05,0,1)*0+fg*(lum<.16);fig=cv2.GaussianBlur(fig,(0,0),.7)[...,None];J=I*.16+bg*.9+np.array([.10,.03,.008],F);refl=np.clip((.13-lum)/.05,0,1)[...,None]*(1-m);J=J*(1-refl*.75);yield grade(J*(1-fig)+I*.25*fig,f,1.,.2)
    elif k=='10b':
        S=Still('10b',(1.0,1.09),crop=(.5,.5,.97),par=.5);G=flames(560,520,[(150+i*37,500,26,18,1.2) for i in range(8)],80,7,cool=.0165);E=Emb(26,2,(560,900,60,380),(1.0,-1.8))
        for f in range(N):
            I=S(f/N)*1.5;t,sm=next(G);x,y=S.xy(f/N);w=int(np.argmin(np.abs(x[0]-.545*S.w)));h=int(np.argmin(np.abs(y[:,0]-.60*S.h)));sk=cv2.GaussianBlur((S.D>400).astype(F),(0,0),.8)[...,None];gl=np.exp(-(((X-w)/400)**2+((Y-h+90)/250)**2))[...,None]*np.array([.42,.12,.025],F)*(.9+.1*np.sin(f*.9));J=addfire(I+gl,t,sm,w-int(280*.80),h-int(500*.80),1.,.5,.06,.80);I=(I+gl*.25)*(1-sk)+J*sk;I=I+bl(np.clip(J-I,0,3)*sk,40,4)*.12;yield grade(E.draw(I,f),f,1.2,.2)
    elif k in('11a','11b'):
        p,B=paper();h,w=p.shape[:2];r=np.random.default_rng(4);wet=fbm(11,40,26,w,h);cv=[]
        for i,(cx,y0,y1) in enumerate(((B[5]+4,250,640),(B[8],430,900),(B[10],180,520),(B[7],700,1010))): d=np.maximum(np.abs(np.mgrid[0:h,0:w][1]-cx)-34,np.maximum(y0-np.mgrid[0:h,0:w][0],np.mgrid[0:h,0:w][0]-y1)).astype(F);cv.append(d+(wet-.5)*46)
        for f in range(N):
            q=p.copy();u=f/N
            if k=='11b':
                for i,d in enumerate(cv): a=np.clip((f-i*6)/9,0,1);a=a*a*(3-2*a);m=np.clip(((a*64-46)-d)/5+.5,0,1)*(a>0);e=np.exp(-((d-(a*64-46)-6)/9)**2)*.35*(a>0);q=q*(1-np.maximum(m,e)[...,None])
            z=1.0+.08*u if k=='11a' else 1.22+.10*u;ww=w*.74/z;hh=ww*H/W;cx,cy=(w*(.56-.05*u),h*.47) if k=='11a' else (w*.55,h*.49);A=np.float32([[0,0],[W,0],[W,H],[0,H]]);Bq=np.float32([[cx-ww*.60,cy-hh*.62],[cx+ww*.56,cy-hh*.52],[cx+ww*.47,cy+hh*.50],[cx-ww*.49,cy+hh*.44]]);I=cv2.warpPerspective(q,cv2.getPerspectiveTransform(Bq,A),(W,H),flags=cv2.INTER_AREA)
            b=np.clip(np.abs(Y/H-.52)*3.4-.75,0,1)[...,None];I=I*(1-b)+cv2.GaussianBlur(I,(0,0),7)*b;l=(.10+1.15*np.exp(-(((X-W*.44)/470)**2+((Y-H*.44)/300)**2)))*(.93+.05*np.sin(f*.9)*np.sin(f*.31));yield grade(I*l[...,None]*np.array([1.1,.93,.74],F),f,1.35,.2,1.0,.6)
    elif k=='12a':
        S=Still('12a',(1.0,1.10),crop=(.5,.55,.88));G=flames(520,640,[(260,560,40,46,1.15),(238,535,26,40,1.),(282,535,26,40,1.)],60,4,cool=.026);E=Emb(26,6,(480,800,0,400),(.3,-4.))
        for f in range(N): u=f/N;dx=int(260*(1-min(1,f/12))**2);I=S(u)*2.4;I=np.where((S.D>50)[...,None],I*.22,I);x,y=S.xy(u);w=int(np.argmin(np.abs(x[0]-.482*S.w)));h=int(np.argmin(np.abs(y[:,0]-.47*S.h)));I=I+np.exp(-(((X-w)/430)**2+((Y-h+90)/330)**2))[...,None]*np.array([.13,.045,.012],F);t,sm=next(G);I=addfire(I,t,sm,w-int(260*1.15),h-int(560*1.15)+34,1.,.12,.08,1.15);I=E.draw(I,f);I=np.roll(I,dx,1);I[:,:dx]=I[:,dx:dx+1] if dx else 0;yield grade(I*(min(1,(f+3)/12)),f,1.05,.2)
    elif k in('13a','13b'):
        import big
        def full():
            for t,sm in big.big(5,52,75): yield np.clip(big.frame(t),0,2)**1.5,sm
        if k=='13a':
            E=Emb(120,9,v=(.4,-7.),sz=2)
            for f,(t,s) in enumerate(full()):
                if f>=N: return
                C=color(t);I=np.zeros((H,W,3),F)+np.array([.03,.008,.002],F);I=I+(C*.52+bl(C,60,8)*.13)*min(1,.45+f/20);yield grade(E.draw(I,f),f,1.0,.14)
        else:
            K=[(t,s) for (t,s),_ in zip(full(),range(49))][::-1];n=30;E=Emb(46,14,v=(.3,-1.2));bgn=fbm(2,3,2)
            for f in range(N):
                I=np.dstack([.005+.024*bgn**3,.003+.008*bgn**3,.002+.003*bgn**3]).astype(F)
                if f<n:
                    u=f/n;C=color(K[f][0]);z=1/(max(.02,(1-u)**1.7));r=np.hypot(X-W/2,(Y-H/2)*1.3)/W;a=u*u*3.*np.exp(-r*3);xx,yy=(X-W/2)*z,(Y-H/2)*z;J=cv2.remap(C,W/2+xx*np.cos(a)-yy*np.sin(a),H/2+xx*np.sin(a)+yy*np.cos(a),1,borderMode=cv2.BORDER_CONSTANT);ed=np.clip(1.0-np.hypot(xx/(W*.50),yy/(H*.50)),0,.6)/.6;ed=np.maximum(ed*ed*(3-2*ed),1-u*14)[...,None];J=J*ed;I=I+J*.56+bl(J,50,8)*.2+np.exp(-((X-W/2)**2+(Y-H/2)**2)/(2*(20+200*(1-u))**2))[...,None]*np.array([2.5,1.,.25],F)*u
                else: u=(f-n);I=I+np.exp(-(((X-W/2)/(300+u*3))**2+((Y-H/2)/(70+u))**2))[...,None]*np.array([.9,.30,.06],F)*np.exp(-u/14)+np.exp(-((Y-H*1.05)/170)**2)[...,None]*np.array([.16,.04,.008],F)*(.8+.2*np.sin(f*.7))
                J=grade(E.draw(I,f),f,1.05,.12)
                if f>=n: u=f-n;J=put(J,'信長の城を',96,.5,.40,u,N-f+9);J=put(J,'燃やしたのは誰か',122,.5,.60,max(0,u-5),N-f+9) if u>=5 else J
                yield J
def top5(k):
    a,d=rdm(f"r/{'5z' if k=='5a' else '5'}_000.exr");h,w=d.shape;m=(a[...,0]>.45)&(a[...,0]>a[...,2]*3)&(np.mgrid[0:h,0:w][0]<h*.62)&(np.abs(np.mgrid[0:h,0:w][1]-w/2)<w*.25);y,x=np.where(m);x0,x1,y0,y1=np.percentile(x,3),np.percentile(x,97),np.percentile(y,2),np.percentile(y,98);print(k,'天主の位置',x0/w,x1/w,y0/h,y1/h);c=1280/w;return ((x0+x1)/2/w,y1/h,(y1-y0)*c/300)
LB={'11a':'イメージ','11b':'イメージ','7b':'イメージ','8b':'イメージ','3b':'イメージ','9a':'イメージ','10a':'イメージ','10b':'イメージ','12a':'イメージ','12b':'イメージ','9b':'イメージ','8a':'イメージ','7a':'イメージ','3a':'イメージ','6a':'イメージ'}
if __name__=='__main__':
    ks=sys.argv[1].split(',');out=sys.argv[2];st=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None;os.makedirs(out,exist_ok=True)
    for s in edl.S:
        for k,f0,n in s['sh']:
            if k not in ks and ks!=['all']: continue
            for f,I in enumerate(shot(k,n)):
                if f>=n: break
                g=f0-s['f0']+f
                if st and f not in st: 
                    if f>max(st): break
                    continue
                for t,a,b,sz,x,y,h in s['tx']:
                    if a<=g<b: I=put(I,t,sz,x,y,g-a,b-g+(4 if b==s['n'] else 0))
                if k not in('6q','13a','13b'): I=small(I,LB.get(k,'復元イメージ'))
                cv2.imwrite(f'{out}/{f0+f:05d}.jpg',(np.clip(I,0,1)*255).astype(np.uint8)[...,::-1],[1,95])
