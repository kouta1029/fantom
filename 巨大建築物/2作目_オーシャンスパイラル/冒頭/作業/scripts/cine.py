# 映画調の試し: 暗部を締め、光を絞り、レンズのくせと粒子、横長の画面を足す(本番のcomp.pyは変えない)
import sys;sys.path.insert(0,'scripts')
import comp as C
from comp import *;_x,_y=C._x,C._y
def blur(A,r,k=4):
    I=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).resize((W//k,H//k),Image.BOX).filter(ImageFilter.GaussianBlur(r/k)).resize((W,H),Image.BICUBIC);return np.asarray(I,np.float32)/255
def look(A,t,cx,cy):
    d=np.sqrt(((_x-cx*W)/(W*.62))**2+((_y-cy*H)/(H*.80))**2)[...,None]
    n=(cloud(3)[:H]*.6+cloud(4)[:H]*.4)[...,None];A=A*(1-.16*n)+np.array([.03,.10,.13],np.float32)*n*.30      # 濁りのむら
    w=np.clip((d-.62)/.75,0,1);A=A*(1-w)+blur(A,9)*w                                                        # 端のぼけ
    L=A@np.array([.25,.6,.15],np.float32);L=L[...,None];warm=np.clip((A[...,:1]-A[...,2:]*.75)*2.2,0,1)
    A=A*(1-.60*np.clip(d-.18,0,1)**1.1);A=np.clip(A,0,None)**1.28*1.12                                        # 主役へ光を絞る
    A=A*(1-warm)*np.array([.72,.98,.98],np.float32)+A*warm*np.array([1.18,.90,.58],np.float32)               # 水は青緑、灯りは琥珀
    h=np.clip(L-.50,0,1)*warm;H_=blur(np.repeat(h,3,2),42)*2.0+blur(np.repeat(h,3,2),130,8)*1.7;A=A+H_*np.array([1.,.52,.22],np.float32)   # 灯りのにじみ
    R_=np.asarray(Image.fromarray((np.clip(A[...,0],0,1)*255).astype(np.uint8)).resize((W+6,H+4),Image.BICUBIC).crop((3,2,W+3,H+2)),np.float32)/255;A=A.copy();A[...,0]=R_
    g=np.random.default_rng(int(t*24)).normal(0,1,(H//2+1,W//2+1)).astype(np.float32);g=np.asarray(Image.fromarray(g).resize((W,H),Image.BICUBIC));return A+g[...,None]*.016*(1-.5*np.clip(L,0,1))
def cine(f,cx,cy):
    t=f/24;A=look(seq('desc',f),t,cx,cy);s=snow(t);A=A if s is None else A+s*.5
    im=Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8));d=ImageDraw.Draw(im);d.rectangle((0,0,W,137),fill=0);d.rectangle((0,942,W,H),fill=0)
    v=depth(t);text(im,f'{v:,}',84,870,46,FG,.92,'l',w=500);text(im,'m',84+font(46,500).getlength(f'{v:,}')+9,877,26,FG,.8,'l',w=500);return im
S=Image.new('RGB',(1920,1080*2//2+0),(0,0,0));P=[(160,.5,.62),(200,.45,.5)]
S=Image.new('RGB',(1920,1128),(14,16,20))
for i,(f,x,y) in enumerate(P):
    a,b=frame(f),cine(f,x,y);b.save(f'test/cine_{f}.png')
    for j,(m,n) in enumerate(((a,'いま'),(b,'映画調の試し'))):
        S.paste(m.resize((952,536),Image.LANCZOS),(j*968,i*564+28));text(S,n,j*968+8,i*564+14,20,FG,1,'l',w=600)
S.save('../確認用/静止画/比較_いまと映画調.jpg',quality=93)
