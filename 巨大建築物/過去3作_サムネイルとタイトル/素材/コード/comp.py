import cv2,numpy as np,sys
W,H=1920,1080; O='/home/claude/w/out/'
def rd(p): a=cv2.imread(p,-1); q=255 if a.dtype==np.uint8 else 65535; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/q; return a[...,:3][...,::-1],(a[...,3:4] if a.shape[2]==4 else np.ones((H,W,1),np.float32))
Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=W; Y/=H
def hx(h): return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],np.float32)
def grad(st,v=None): v=Y if v is None else v; q=[s[0] for s in st]; c=np.array([hx(s[1]) for s in st]); return np.stack([np.interp(v,q,c[:,i]) for i in range(3)],-1).astype(np.float32)
def blur(a,s):
    k=4 if s>12 else 1
    if k==1: return cv2.GaussianBlur(a,(0,0),s)
    b=cv2.resize(a,(W//k,H//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b,(0,0),s/k),(W,H)).reshape(a.shape)
def stars(seed,n=1100,fade=None):
    r=np.random.default_rng(seed); a=np.zeros((H,W,3),np.float32)
    for _ in range(n): x,y=r.uniform(0,W),r.uniform(0,H); v=r.random()**4; c=np.array([.8+.2*r.random(),.88,1.])*(.25+.85*v); cv2.circle(a,(int(x*8),int(y*8)),int(8*(.7+1.1*v)),c.tolist(),-1,cv2.LINE_AA,3)
    a=a+blur(a,3)*.5; return a if fade is None else a*fade[...,None]
def fb(sx,sy,seed,oc=6):
    r=np.random.default_rng(seed); s=np.zeros((H,W),np.float32); a=1.
    for i in range(oc): s+=a*cv2.resize(r.random((max(2,int(sy*2**i)),max(2,int(sx*2**i)))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); a*=.5
    return (s-s.min())/(s.max()-s.min())
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def sat(x,k): l=x.mean(-1,keepdims=True); return l+(x-l)*k
def save(x,n,seed=1):
    x=x+np.random.default_rng(seed).normal(0,.006,(H,W,1)).astype(np.float32); cv2.imwrite(O+n,(np.clip(x,0,1)[...,::-1]*255+.5).astype(np.uint8)); print(n)
def bloom(x,t=.7,k=.5): b=np.maximum(x-t,0); return x+(blur(b,6)*.5+blur(b,24)*.7+blur(b,80)*.8)*k
def sa(f):
    c,a=rd(f); c=c*a; hz=.829; s=grad([(0,'#02030C'),(.34,'#030B2A'),(.58,'#072660'),(.73,'#155AA8'),(.80,'#4FA6DC'),(hz,'#B8E4FA')]); s+=stars(3,1300,1-sm(.30,.62,Y))
    cl=fb(9,40,7); m=(sm(.50,.78,cl)*np.exp(-((Y-.775)/.035)**2))[...,None]; s=s*(1-m*.5)+hx('#D6ECFA')*m*.5
    c=c*(1-.55*np.exp(-np.maximum(Y-hz,0)/.02))[...,None]+hx('#9CCBE8')*(.55*np.exp(-np.maximum(Y-hz,0)/.02))[...,None]*a; c=c*np.array([.55,.82,1.08],np.float32); x=c+s*(1-a)
    # ケーブル。上へいくほど細く
    cx=.5915; d=np.abs(X-cx)*W; w=1.6+3.4*sm(.1,.9,Y); core=np.exp(-(d/w)**2)*(Y<.915)*sm(-.0,.03,Y+.02); gl=(np.exp(-d/12)*.6+np.exp(-d/60)*.22)*(Y<.915); x=x+core[...,None]*np.array([1,1,1])*1.2+gl[...,None]*hx('#22C8FF')*1.05
    save(sat(x,1.05),'bg_sa.png')
def sb(f):
    c,a=rd(f); c=c*a; s=grad([(0,'#030409'),(1,'#0A0D16')])+stars(9,500)*.55; g=np.exp(-(((X-.565)*1.78)**2+(Y-.415)**2)/.05)[...,None]; s=s+hx('#7A1406')*g*.75
    red=np.clip(c[...,0:1]-c[...,2:3]-.03,0,1); c=c*(1-red*.9*np.array([0,.55,.95],np.float32)); x=c*1.06+s*(1-a); x=bloom(sat(x,1.12),.62,.6); save(x,'bg_sb.png')
def sc(f):
    c,a=rd(f); c=c*a; s=grad([(0,'#02040C'),(1,'#050B1C')])+stars(5,900); x=c+s*(1-a); v=1-.35*sm(.0,.32,.32-X)[...,None]*0; x=bloom(sat(x*v,1.08),.80,.5); save(x,'bg_sc.png')
if __name__=='__main__': globals()[sys.argv[1]](sys.argv[2])
