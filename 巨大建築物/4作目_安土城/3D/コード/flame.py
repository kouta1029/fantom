"""2次元の流体計算で炎と煙を作る。単位はピクセル、1コマ=1/24秒"""
import numpy as np,cv2,scipy.fft as sf
F=np.float32
class Fire:
    def __init__(s,W,H,seed=1,buoy=1.0,cool=.045,conf=.28,wind=.5):
        s.W,s.H=W,H;s.u=np.zeros((H,W),F);s.v=np.zeros((H,W),F);s.T=np.zeros((H,W),F);s.S=np.zeros((H,W),F)
        s.X,s.Y=np.meshgrid(np.arange(W,dtype=F),np.arange(H,dtype=F));s.r=np.random.default_rng(seed);s.b,s.c,s.k,s.wind=buoy,cool,conf,wind
        kx=np.fft.rfftfreq(W)*2*np.pi;ky=np.fft.fftfreq(H)*2*np.pi;s.kx,s.ky=kx[None].astype(F),ky[:,None].astype(F);k2=s.kx**2+s.ky**2;k2[0,0]=1;s.k2=k2
        s.N=[s.noise(q) for q in(9,22,60)];s.t=0
    def noise(s,q):
        n=s.r.standard_normal((s.H,s.W)).astype(F);n=sf.irfft2(sf.rfft2(n)*np.exp(-s.k2*q*q/8),s=(s.H,s.W)).astype(F);return n/n.std()
    def adv(s,f,dt,mc=False,b=cv2.BORDER_CONSTANT):
        x,y=s.X-s.u*dt,s.Y-s.v*dt;g=cv2.remap(f,x,y,cv2.INTER_LINEAR,borderMode=b)
        if not mc: return g
        h=cv2.remap(g,s.X+s.u*dt,s.Y+s.v*dt,cv2.INTER_LINEAR,borderMode=b);r=g+.5*(f-h)
        k=np.ones((3,3),np.uint8);lo=cv2.remap(cv2.erode(f,k),x,y,cv2.INTER_NEAREST);hi=cv2.remap(cv2.dilate(f,k),x,y,cv2.INTER_NEAREST);return np.clip(r,lo,hi)
    def step(s,src,dt=1.):
        """src: 燃える強さの地図(0-1)"""
        s.t+=dt;t=int(s.t*5);R=lambda n,a,b:np.roll(n,(a,b),(0,1))
        n=R(s.N[0],-t,t//4)*.35+R(s.N[1],-t//2,-t//3)*.8
        a=np.clip(src*1.25*(.62+.55*n),0,1.35);s.T=np.maximum(s.T*(1-.25*dt*(src>.02)),a) if False else np.maximum(s.T,a)
        s.S=np.minimum(s.S+.045*dt*a+.05*dt*np.clip(s.T*(1.0-s.T)*4,0,1),1.6)
        s.v-=dt*s.b*(s.T*.95+s.S*.035)
        s.u+=dt*(s.wind*.02*(s.S>.01)+.16*R(s.N[1],-t//3,t//5)*np.clip(s.T,0,1));
        w=cv2.Sobel(s.v,cv2.CV_32F,1,0,ksize=3,scale=.125)-cv2.Sobel(s.u,cv2.CV_32F,0,1,ksize=3,scale=.125);m=np.abs(w)
        gx=cv2.Sobel(m,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(m,cv2.CV_32F,0,1,ksize=3);l=np.sqrt(gx*gx+gy*gy)+1e-4
        s.u+=dt*s.k*gy/l*w*3;s.v-=dt*s.k*gx/l*w*3
        s.u=s.adv(s.u,dt)*(1-.02*dt);s.v=s.adv(s.v,dt)*(1-.02*dt)
        A=sf.rfft2(s.u,workers=4);B=sf.rfft2(s.v,workers=4);d=(A*s.kx+B*s.ky)/s.k2
        ex=.55*sf.irfft2(0*A) if False else 0
        s.u=sf.irfft2(A-d*s.kx,s=(s.H,s.W),workers=4).astype(F);s.v=sf.irfft2(B-d*s.ky,s=(s.H,s.W),workers=4).astype(F)
        q=np.sqrt(s.u**2+s.v**2);g=np.minimum(1,15/(q+1e-3));s.u*=g;s.v*=g
        s.T=s.adv(s.T,dt,True);s.S=s.adv(s.S,dt,True)*(1-.006*dt)
        if s.t%3<dt: s.T=cv2.GaussianBlur(s.T,(0,0),.75)
        s.T=np.clip(s.T-dt*s.c*(.35+1.3*(1-np.clip(s.T,0,1))**1.0),0,1.4)
def color(T):
    """温度から光の色へ（RGB、直線の明るさ）"""
    t=np.clip(T,0,1.35);e=np.clip((t-.06)/1.0,0,1.3)
    return np.dstack([3.3*e**1.15,1.55*e**2.0,.42*e**3.6])*(1+.6*e[...,None])
