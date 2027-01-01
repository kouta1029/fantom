"""新しい3Dの絵に、空、月、霧、砂ぼこりを重ねて、映画の色にする"""
import sys; sys.path[:0]=['/root/iz3']
import numpy as np,cv2,OpenEXR,functools
from film import film
def load(p):
    e=OpenEXR.File(p); I={n:q.pixels for x in e.parts for n,q in x.channels.items()}; c=next(v for k,v in I.items() if k.endswith('Combined')); z=next(v for k,v in I.items() if 'Depth' in k or k.endswith('.Z')); z=np.asarray(z); z=z[...,0] if z.ndim==3 else z; return c[...,:3].astype(np.float32),c[...,3].astype(np.float32),np.minimum(z,3000).astype(np.float32)
@functools.lru_cache(None)
def fbm(seed,n=1024,beta=1.9):
    r=np.random.default_rng(seed); f=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.rfftfreq(n)[None]); f[0,0]=1; x=np.fft.irfft2(np.fft.rfft2(r.normal(0,1,(n,n)))*f**(-beta/1.),s=(n,n)); x-=x.mean(); return (x/x.std()).astype(np.float32)
def noise(seed,h,w,sx,sy,ox,oy,beta=1.7):
    """流れる雲や霧のむら"""
    t=fbm(seed,1024,beta); X,Y=np.meshgrid((np.arange(w,dtype=np.float32)/w*sx*1024+ox*1024),(np.arange(h,dtype=np.float32)/h*sy*1024+oy*1024)); return cv2.remap(t,X%1024,Y%1024,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def col(h): h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return np.array([((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in v],np.float32)
def mist(I,al,Z,sky,fogc,d0,L,den=None):
    s_=max(4,d0*.28); x_=Z-d0; f=1-np.exp(-np.clip(.5*(x_+np.sqrt(x_*x_+s_*s_)),0,3000)/L*(1 if den is None else den)); f=np.where(al>0,f,1.); J=I+0; J=J*(1-f[...,None])+(fogc if np.ndim(fogc)==3 else np.asarray(fogc)[None,None])*(f*al)[...,None]; return J+sky*(1-al)[...,None]
def grad(h,w,st):
    y=np.linspace(0,1,h); return np.stack([np.interp(y,[s for s,_ in st],[col(c_)[i]*1. for _,c_ in st]) for i in range(3)],-1).astype(np.float32)[:,None].repeat(w,1)
def moon(h,w,cx,cy,r,gl=1.):
    Y,X=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot(X-cx*w,Y-cy*h)/(r*h); disc=np.clip((1-d)*r*h/1.5+.5,0,1); t=noise(31,h,w,1.6,.9,.1,.2,1.5); m=disc*(1.0-.20*np.clip(t,-.4,1.4))*(1-.25*np.clip(d,0,1)**3); halo=np.exp(-np.maximum(d-1,0)*1.1)*.16+np.exp(-np.maximum(d-1,0)*.30)*.07; return m[...,None]*np.array([1.5,1.42,1.22],np.float32)*1.5+halo[...,None]*np.array([.62,.78,1.05],np.float32)*gl
def night(p,u,dust=0.,t=0.,seed=0,exp=.35,MOON=(.44,.40,.155)):
    """月夜。dust:砂ぼこりの濃さ"""
    I,al,Z=p; h,w=al.shape; sky=grad(h,w,((0,'#0E1524'),(.55,'#1B2A40'),(1,'#33465C')))*.8; cl=np.clip(noise(5,h,w,.9,1.5,t*.006,0)*.5+.35,0,1.4)[...,None]; mo=moon(h,w,*MOON); sky=sky*(1-.35*cl)+cl*np.array([.030,.042,.060],np.float32)+mo*(1-.35*np.clip(cl-.35,0,1)); low=np.linspace(0,1,h)[:,None]**3; n=noise(9,h,w,.8,.6,-t*.02,0); J=mist(I,al,Z,sky,np.array([.040,.060,.090],np.float32),30,120,np.clip(1+.35*n,.3,2))
    if dust>0:
        Y,X=np.mgrid[0:h,0:w].astype(np.float32); X=(X/w-.56)/.62; Y=(1-Y/h); a=noise(17,h,w,.55,.42,-.020*t,.10*t,1.75)*.5+noise(18,h,w,1.5,1.1,.03*t,.18*t,1.55)*.28; top=.30+.62*min(1,t/1.1); D=np.clip((top-Y)*3.0+a*1.1-.5*np.abs(X)**2.2,0,3)*dust; k=1-np.exp(-D*1.5); sh=np.clip(.55+.42*(noise(17,h,w,.55,.42,-.020*t+.012,.10*t-.02,1.75)*-.5+a),.15,1.6); d=np.hypot((np.arange(w)/w-MOON[0])[None]*w/h,(np.arange(h)/h-MOON[1])[:,None]); gl=.35+1.5*np.exp(-d*2.6); J=J*(1-k[...,None])+(k*sh*gl)[...,None]*np.array([.120,.128,.140],np.float32)
    return film(J,seed,exp=exp,bloom=.30,con=1.12,sat=1.0,vig=.45,grain=.02).astype(np.float32)
def dusk(p,seed=0,t=0.,low=1.):
    I,al,Z=p; h,w=al.shape; sky=grad(h,w,((0,'#5E7288'),(.35,'#A99E98'),(.55,'#F0B277'),(.72,'#FFD9A0'),(1,'#E8C49A')))*1.15; X=np.linspace(0,1,w)[None]; Y=np.linspace(0,1,h)[:,None]; sky+=np.exp(-(((X-.80)/.30)**2+((Y-.47)/.20)**2))[...,None]*np.array([.95,.55,.22],np.float32); cl=np.clip(noise(5,h,w,.8,2.2,t*.004,.3),0,2)[...,None]; sky*=1-.10*cl; fc=(np.array([.50,.40,.33],np.float32)[None,None]*(1+.8*np.exp(-((X-.8)/.4)**2))[...,None]*np.ones((h,1,1),np.float32)).astype(np.float32); n=noise(9,h,w,.7,.5,-t*.02,0); gy=np.clip((Y-.5)/.5,0,1)**1.2; J=mist(I,al,Z,sky,fc,150,150,np.clip(1+.4*n+1.2*gy*low,.25,3)); return film(J,seed,exp=.12,bloom=.26,con=1.14,sat=1.0,vig=.35,grain=.014).astype(np.float32)
def dawn(p,seed=0,t=0.):
    I,al,Z=p; h,w=al.shape; sky=grad(h,w,((0,'#6F8497'),(.4,'#C9B8A4'),(.72,'#FFD39A'),(1,'#F7C48C')))*1.2; X=np.linspace(0,1,w)[None]; Y=np.linspace(0,1,h)[:,None]; s=np.exp(-(((X-.30)/.26)**2+((Y-.60)/.30)**2)); sky+=s[...,None]*np.array([1.1,.68,.30],np.float32); n=noise(9,h,w,.7,.5,-t*.03,0); fc=(np.array([.55,.45,.37],np.float32)[None,None]*(.8+1.1*np.exp(-((X-.30)/.35)**2))[...,None]*np.ones((h,1,1),np.float32)).astype(np.float32); J=mist(I,al,Z,sky,fc,14,75,np.clip(1+.4*n,.3,2)); return film(J,seed,exp=.05,bloom=.28,con=1.16,sat=1.0,vig=.38,grain=.014).astype(np.float32)
def seafog(p,seed=0,t=0.):
    I,al,Z=p; h,w=al.shape; sky=grad(h,w,((0,'#8E9DA3'),(.42,'#D8CDB8'),(1,'#CFC6B4'))); X=np.linspace(0,1,w)[None]; Y=np.linspace(0,1,h)[:,None]; g_=np.exp(-(((X-.60)/.26)**2+((Y-.34)/.26)**2))[...,None]; sky=sky*.62+g_*np.array([.62,.42,.22],np.float32); n=noise(9,h,w,.6,.35,-t*.025,0,1.8); fc=(np.array([.36,.37,.36],np.float32)[None,None]*(.75+.8*np.exp(-((X-.60)/.35)**2))[...,None]*np.ones((h,1,1),np.float32)).astype(np.float32); J=mist(I*np.array([.55,.62,.70],np.float32),al,Z,sky,fc,9,62,np.clip(1+.55*n,.2,2.4)); return film(J,seed,exp=.0,bloom=.22,con=1.16,sat=.95,vig=.4,grain=.015).astype(np.float32)
