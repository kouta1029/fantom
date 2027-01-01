"""コマを仕上げて f/ に書く。 comp.py 始め 終わり [飛ばし]"""
import sys,os,json,numpy as np,cv2
from film import film
from text import line
import warp
W,H=1280,720; FPS=24; N3=698; END=936
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
PAP=np.array([236,231,220],np.float32); INK=np.array([28,28,33],np.float32); RED=np.array([178,52,38],np.float32)
def stamp(im,m,x,y,col,a):
    """mを左上(x,y)に置く。小数の位置もなめらかに"""
    h,w=m.shape; xi,yi=int(np.floor(x)),int(np.floor(y)); m=cv2.warpAffine(m,np.float32([[1,0,x-xi],[0,1,y-yi]]),(w+1,h+1)); h,w=m.shape
    x0,y0=max(0,xi),max(0,yi); x1,y1=min(W,xi+w),min(H,yi+h); s=(m[y0-yi:y1-yi,x0-xi:x1-xi]*a)[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-s)+col*s
def seg(im,p,q,col,a,w=1.4):
    m=np.zeros((H*2,W*2),np.uint8); cv2.line(m,(int(p[0]*32),int(p[1]*32)),(int(q[0]*32),int(q[1]*32)),255,max(1,round(w*2)),cv2.LINE_AA,4); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255*a; im[:]=im*(1-m[...,None])+col*m[...,None]
T1=line('高さ48mの神殿は、',54,700,.05); T2=line('本当にあったのか',54,700,.05); L48=line('48m',34,700,.02); LI=line('言い伝え',19,600,.10); RE=line('復元イメージ',19,600,.14); NUM={m:line(str(m),14,500) for m in(0,10,20,30,40)}
def grain(im,seed,g=2.2): n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),.55); return im+(n/n.std()*g)[...,None]
def caption(im,a):
    if a<=0: return im
    f=im.astype(np.float32); m=np.pad(RE,14); stamp(f,np.clip(cv2.GaussianBlur(m,(0,0),5)*2.2,0,1),42-14,650-14,np.array([20,22,24],np.float32),.40*a); stamp(f,RE,42,650,np.array([246,243,234],np.float32),.92*a); return np.clip(f+.5,0,255).astype(np.uint8)
def part3(n,last,art,P):
    t=n/FPS; u=(n-N3)/FPS; s=1+.040*(u/9.9)**1.15; cx,cy=560,330; A2=np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]); fx=lambda x,y:(x*s+cx*(1-s),y*s+cy*(1-s))
    ph=film(last,n).astype(np.float32); ph=cv2.warpAffine(ph,A2,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    A1=np.float32([[s/2,0,cx*(1-s)],[0,s/2,cy*(1-s)]]); ink,wash=[cv2.warpAffine(a,A1,(W,H),flags=cv2.INTER_LINEAR) for a in art]
    k=ss(.0,1.3,u); g=ph@np.array([.3,.59,.11],np.float32); ph=ph*(1-k)+g[...,None]*np.array([1.01,1.,.97],np.float32)*k
    q=ss(.7,2.6,u); li=ss(.35,1.9,u); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-.055*np.clip(np.hypot((xx-W/2)/W*2,(yy-H/2)/H*1.5)-.5,0,1)
    im=ph*(1-q)+(PAP*vg[...,None])*q
    # 左の、ものさしの場所は、木の線を淡くする
    d=1-.80*np.exp(-((xx-205)/85)**4)*ss(1.0,2.2,u); m=np.clip(ink*.92*d+wash,0,1)*li; im=im*(1-m[...,None])+INK*m[...,None]
    X=205.; y0,y1=P['base'][1]/2,P['tip'][1]/2; Y=lambda h:fx(X,y0+(y1-y0)*h/48.)
    a=ss(.55,1.3,u); top=52*ss(.6,1.7,u)
    if a>0:
        seg(im,Y(0),Y(max(.1,top)),INK,.85*a,1.5)
        for h in range(0,51,2):
            if h<=top: x,y=Y(h); big=h%10==0; seg(im,(x-(13 if big else 6),y),(x,y),INK,.8*a,1.3 if big else .9)
            if h<=top and h in NUM: x,y=Y(h); m_=NUM[h]; stamp(im,m_,x-20-m_.shape[1],y-17.,INK,.75*a)
        r=ss(.95,2.35,u); w=ss(2.2,2.7,u)*(1+.9*ss(3.6,4.8,u)); v=48*r+w*(.36*np.sin(u*17.3)*np.sin(u*2.9+.6)+.22*np.sin(u*29.1+1)); x,y=Y(v)
        m_=np.zeros((60,120),np.uint8); cv2.fillPoly(m_,[np.int32([(20,30),(56,20),(56,40)])],255,cv2.LINE_AA); m_=cv2.resize(m_,(60,30),interpolation=cv2.INTER_AREA).astype(np.float32)/255; stamp(im,m_,x-7,y-15,RED,a)
        b=ss(2.3,2.9,u); stamp(im,L48,x+22,y-52,RED,b); stamp(im,LI,x+27,y+2,INK,.9*b)
        tx,ty=fx(P['tip'][0]/2-36,y1); xs=np.arange(x+28,x+28+(tx-x-28)*b,9)
        for xa in xs: seg(im,(xa,ty),(min(xa+4,tx),ty),RED,.55*b,1.)
    c=ss(35.58,35.72,t)
    if c>0: stamp(im,T1,698,128,INK,c); stamp(im,T2,698,205,INK,c)
    return np.clip(grain(im,n)+.5,0,255).astype(np.uint8)
def out(n,im): cv2.imwrite(f'f/{n:04d}.jpg',im[...,::-1],[1,97])
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 1
    for n,im in warp.frames(a,min(b,N3)):
        if n%st: continue
        t=n/FPS; im=film(im,n); im=caption(im,ss(23.,23.6,t)*(1-ss(28.2,28.7,t)) if n>=528 else 0)
        if t<1.3: im=(im*ss(-.1,1.3,t)).astype(np.uint8)
        out(n,im)
    if b>N3:
        last=warp.load(697)[0]; z=np.load('art.npz'); art=(z['ink'],z['wash']); P=json.load(open('ink.json'))
        for n in range(max(a,N3),b):
            if n%st==0: out(n,part3(n,last,art,P))
