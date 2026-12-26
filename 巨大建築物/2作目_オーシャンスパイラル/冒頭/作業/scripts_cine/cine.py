# 映画調の試し: 暗部を締め、光を絞り、レンズのくせと粒子、横長の画面を足す(本番のcomp.pyは変えない)
import sys;sys.path.insert(0,'scripts_cine')
import comp as C
from comp import *;_x,_y=C._x,C._y
def blur(A,r,k=4):
    I=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).resize((W//k,H//k),Image.BOX).filter(ImageFilter.GaussianBlur(r/k)).resize((W,H),Image.BICUBIC);return np.asarray(I,np.float32)/255
def look(A,t,cx,cy):
    d=np.sqrt(((_x-cx*W)/(W*.62))**2+((_y-cy*H)/(H*.80))**2)[...,None]
    n=(cloud(3)[:H]*.6+cloud(4)[:H]*.4)[...,None];A=A*(1-.16*n)+np.array([.03,.10,.13],np.float32)*n*.30      # 濁りのむら
    w=np.clip((d-.62)/.75,0,1);A=A*(1-w)+blur(A,9)*w                                                        # 端のぼけ
    L=A@np.array([.25,.6,.15],np.float32);L=L[...,None];warm=np.clip((A[...,:1]-A[...,2:]*.75)*2.2,0,1)
    A=A*(1-.45*np.clip(d-.30,0,1)**1.2);A=np.clip(A,0,None)**1.22*1.22                                        # 主役へ光を絞る
    A=A*(1-warm)*np.array([.72,.98,.98],np.float32)+A*warm*np.array([1.18,.90,.58],np.float32)               # 水は青緑、灯りは琥珀
    h=np.clip(L-.34,0,1)*warm;H_=blur(np.repeat(h,3,2),36)*2.4+blur(np.repeat(h,3,2),120,8)*2.6;A=A+H_*np.array([1.,.52,.22],np.float32)   # 灯りのにじみ
    R_=np.asarray(Image.fromarray((np.clip(A[...,0],0,1)*255).astype(np.uint8)).resize((W+6,H+4),Image.BICUBIC).crop((3,2,W+3,H+2)),np.float32)/255;A=A.copy();A[...,0]=R_
    g=np.random.default_rng(int(t*24)).normal(0,1,(H//2+1,W//2+1)).astype(np.float32);g=np.asarray(Image.fromarray(g).resize((W,H),Image.BICUBIC));return A+g[...,None]*.020*(1-.5*np.clip(L,0,1))
def expo(t):return .80+.26*ss(5.2,7.0,t)-.10*ss(7.6,8.8,t)                     # 露出がゆっくり追いつく
def cine(f):
    t=f/24;cx=.5+.10*math.sin(t*.5);A=look(seq('desc',f)*expo(t),t,cx,.52);s=snow(t);A=A if s is None else A+s*.55*blur(np.ones((H,W,3),np.float32),4)
    im=Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8));gauge(im,t);return im
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        C.SEQ=sys.argv[2];os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[4:]):cine(f).save(f'{sys.argv[3]}/{f:04d}.jpg',quality=94)
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];C.SEQ='seq_cine'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','3','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','24',o],stdin=subprocess.PIPE)
        for f in range(a,b):p.stdin.write(cine(f).tobytes())
        p.stdin.close();sys.exit(p.wait())
