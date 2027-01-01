"""線、文字、ものさし、紙の粒 (1章の comp1.py と同じもの)"""
import math,numpy as np,cv2
from text import line
W,H=1280,720; PAP=np.array([236,231,220],np.float32); INK=np.array([28,28,33],np.float32); RED=np.array([178,52,38],np.float32); WHT=np.array([246,243,234],np.float32); BLK=np.array([16,18,20],np.float32); RDL=np.array([226,84,62],np.float32)
def ss(a,b,t): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
# --- 線 ---
def stamp(im,m,x,y,col,a):
    h,w=m.shape; xi,yi=int(np.floor(x)),int(np.floor(y)); m=cv2.warpAffine(m,np.float32([[1,0,x-xi],[0,1,y-yi]]),(w+1,h+1)); h,w=m.shape; x0,y0=max(0,xi),max(0,yi); x1,y1=min(W,xi+w),min(H,yi+h)
    if x1<=x0 or y1<=y0: return
    s=(m[y0-yi:y1-yi,x0-xi:x1-xi]*a)[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-s)+col*s
def lines(ps,w=1.4,scale=2):
    """折れ線の束を、なめらかな濃さの面にする"""
    m=np.zeros((H*scale,W*scale),np.uint8)
    for p in ps: cv2.polylines(m,[np.int32(np.asarray(p)*scale*16)],False,255,max(1,round(w*scale)),cv2.LINE_AA,4)
    return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def blend(im,m,col): m=m[...,None]; im[:]=im*(1-m)+col*m
def shad(im,m,a=.45): blend(im,np.clip(cv2.GaussianBlur(cv2.resize(m,(W//2,H//2)),(0,0),2.2)*1.6,0,1)[...] .repeat(2,0).repeat(2,1)*a,BLK)
_t={}
def T(tx,sz,w=600,sp=.08):
    if (tx,sz) not in _t: _t[tx,sz]=line(tx,sz,w,sp)
    return _t[tx,sz]
def label(im,tx,sz,x,y,a,col=WHT,w=600,sh=True):
    if a<=0: return
    m=T(tx,sz,w)
    if sh: q=np.pad(m,16); stamp(im,np.clip(cv2.GaussianBlur(q,(0,0),5)*2.,0,1),x-16,y-16,BLK,.42*a)
    stamp(im,m,x,y,col,a)
RX,RY0,RY1=66.,604.,96.
def ruler(im,v,a,dark=False,num=1.,lab=None,la=0.):
    """左のものさし。v:針の高さ(m)"""
    if a<=0: return
    Y=lambda h:RY0+(RY1-RY0)*h/50; ink=INK if dark else WHT; rd_=RED if dark else RDL; ps=[[(RX,Y(0)),(RX,Y(50))]]; ps2=[]
    for h in range(0,51,2): (ps if h%10==0 else ps2).append([(RX-(12 if h%10==0 else 6),Y(h)),(RX,Y(h))])
    ps.append([(RX,Y(0)),(RX,Y(-2))]); m=np.maximum(lines(ps,1.5),lines(ps2,1.)); 
    if not dark: shad(im,m,.5*a)
    blend(im,m*a*.92,ink)
    for h in range(0,51,10): t=T(str(h),14,500); stamp(im,t,RX-19-t.shape[1]+4,Y(h)-17,ink,.85*a)
    if v is not None:
        y=Y(v); t=np.zeros((60,120),np.uint8); cv2.fillPoly(t,[np.int32([(20,30),(56,18),(56,42)])],255,cv2.LINE_AA); t=cv2.resize(t,(60,30),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        if not dark: stamp(im,cv2.GaussianBlur(t,(0,0),3),RX-7,y-14,BLK,.6*a*num)
        stamp(im,t,RX-7,y-15,rd_,a*num)
        if lab: label(im,lab,22,RX+20,y-31,la*a,rd_ if dark else WHT,700,not dark)
def grain(im,seed,g=2.2): n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),.55); return im+(n/n.std()*g)[...,None]
def cap(im,tx,a,y=640): label(im,tx,21,112,y,a)
