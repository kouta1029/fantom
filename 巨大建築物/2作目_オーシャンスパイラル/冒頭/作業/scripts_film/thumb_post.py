# サムネイルの色づくり: 灯りを琥珀に、にじみ、上からの光、左は暗い水。 python thumb_post.py A 入力.png 出力.png
import sys,math,numpy as np
from PIL import Image,ImageFilter
K,I_,O_=sys.argv[1:4];W,H=1920,1080;A=np.asarray(Image.open(I_).convert('RGB').resize((W,H),Image.LANCZOS),np.float32)/255;y,x=np.mgrid[0:H,0:W].astype(np.float32);V=lambda *v:np.array(v,np.float32)
def blur(B,r):
    k=4 if r<60 else 8;return np.asarray(Image.fromarray((np.clip(B,0,1)*255).astype(np.uint8)).resize((W//k,H//k),Image.BOX).filter(ImageFilter.GaussianBlur(r/k)).resize((W,H),Image.BICUBIC),np.float32)/255
L=(A@V(.25,.6,.15))[...,None];w=np.clip((A[...,:1]-A[...,2:]*.80)*3.2,0,1);B=np.clip(A,0,1)**1.18*1.12;B=B*(1-w)*V(.80,1.,1.03)+B*w*V(1.22,.93,.55)+(B*0)
B=B*(1-w)+w*B;h=np.clip(L-.30,0,1)*w;h3=np.repeat(h,3,2);B=B+(blur(h3,10)*.9+blur(h3,34)*1.3+blur(h3,130)*1.5)*V(1.,.54,.20)
u=x/W;v=y/H;dark=1-.62*np.clip((.56-u)/.42,0,1)-.25*np.clip(v-.45,0,1);B=B*(1-w)*dark[...,None]+B*w
if K!='C' or 1:
    r=np.random.default_rng(5);ang=(u-.70)/(v+.55);ray=sum(np.sin(ang*f+p)*a for f,p,a in((17,1.,.5),(31,2.3,.35),(58,.7,.25),(97,4.,.15)));ray=np.clip(.55+.5*ray,0,1.4);s={'A':.16,'B':.42,'C':.14}[K];g=np.exp(-v/{'A':.30,'B':.17,'C':.35}[K])*np.exp(-((u-.74)/.42)**2)*(.45+.55*ray)*s;B=B+g[...,None]*V(.42,.90,1.)*(1-.6*w)
if K=='B':t=np.exp(-v/.030)*np.exp(-((u-.74)/.36)**2)*.75;B=B+t[...,None]*V(.70,1.,1.)
B=B+np.random.default_rng(1).normal(0,.006,(H,W,1));Image.fromarray((np.clip(B,0,1)*255+.5).astype(np.uint8)).save(O_)
