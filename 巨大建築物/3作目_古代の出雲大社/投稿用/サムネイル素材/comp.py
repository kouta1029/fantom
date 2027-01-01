"""3Dに空を合わせ、色を整える。 comp.py 絵.exr A|B 出力"""
import OpenEXR,numpy as np,cv2,sys
f,K,o=sys.argv[1:4]; p=OpenEXR.File(f).channels()['RGBA'].pixels.astype(np.float32); H,W=p.shape[:2]; r=np.random.default_rng(3)
def fb(sx,sy,seed,oc=6):
    r=np.random.default_rng(seed); s=np.zeros((H,W),np.float32); a=1.
    for i in range(oc): s+=a*cv2.resize(r.random((max(2,int(sy*2**i)),max(2,int(sx*2**i)))).astype(np.float32),(W,H),interpolation=2); a*=.52
    return (s-s.min())/(s.max()-s.min())
hx=lambda h:(np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255)**2.2
y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=W; Y/=H
def grad(st): 
    q=np.array([s[0] for s in st]); c=np.array([hx(s[1]) for s in st]); return np.stack([np.interp(y[:,0,0],q,c[:,i]) for i in range(3)],-1)[:,None].repeat(W,1).astype(np.float32)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
if K=='A':
    s=grad([(0,'#1F4F86'),(.35,'#5F95BF'),(.62,'#F0B878'),(.8,'#FFD9A0')]); c=fb(3,7,11); m=(sm(.52,.80,c)*sm(-.05,.3,Y)*(1-sm(.55,.75,Y)*.6))[...,None]; e=cv2.GaussianBlur(c,(0,0),W/160); lit=np.clip(.55+6*(np.roll(e,int(W/90),1)-e)*-1,0,1)[...,None]; cl=hx('#9A8FA6')*(1-lit)+hx('#FFE6C4')*lit*1.1; s=s*(1-m*.85)+cl*m*.85
    g=np.exp(-(((X-.02)*1.78)**2+(Y-.62)**2)/.09)[...,None]; s+=hx('#FFC070')*g*.5
else:
    s=grad([(0,'#04102C'),(.5,'#123A78'),(.8,'#3B6DB0')]); cx,cy,R=[float(v) for v in sys.argv[4:7]] or (.80,.27,.115); d=np.hypot((X-cx)*W/H,Y-cy); c=fb(3,8,5); st=(r.random((H,W))>.9996)*r.random((H,W)); s+=(cv2.GaussianBlur(st.astype(np.float32),(0,0),W/1900)*6*(1-sm(.4,.7,Y)))[...,None]
    s+=hx('#8FB4F0')*np.exp(-d/.16)[...,None]*.55; mo=(1-sm(R-.003,R+.002,d))[...,None]; tx=.82+.18*fb(26,15,9,5); s=s*(1-mo)+np.array([1.05,1.0,.88],np.float32)*tx[...,None]*mo; m=(sm(.55,.85,c)*sm(.02,.3,Y))[...,None]; s=s*(1-m*.45)+hx('#5F86C4')*(.5+.9*np.exp(-d/.25))[...,None]*m*.45
a=np.clip(p[...,3:],0,1); rgb=p[...,:3]*(1.45 if K=='A' else 2.1); x=rgb+s*(1-a)
b=cv2.GaussianBlur(np.clip(x-.75,0,2),(0,0),W/60); x+=b*.5; x=x/(1+.18*x) if K=='A' else x; x=np.clip(x,0,1)**(1/2.2)
x=np.clip((x-.5)*1.16+.5,0,1); l=x.mean(-1,keepdims=True); x=np.clip(l+(x-l)*(1.04 if K=='A' else 1.10),0,1)
bl=cv2.GaussianBlur(x,(0,0),1.2); x=np.clip(x+(x-bl)*.5,0,1); cv2.imwrite(o,(x[...,::-1]*255+.5).astype(np.uint8))
