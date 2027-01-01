"""1章のコマを仕上げて f/ に書く。 comp1.py 始め 終わり [飛ばし]"""
import sys,os,math,json,numpy as np,cv2,OpenEXR
from film import film
from text import line
from plan import *
import cams
W,H=1280,720; PAP=np.array([236,231,220],np.float32); INK=np.array([28,28,33],np.float32); RED=np.array([178,52,38],np.float32); WHT=np.array([246,243,234],np.float32); BLK=np.array([16,18,20],np.float32); RDL=np.array([226,84,62],np.float32)
ss=cams.ss
# --- 間のコマ(warp.py をこの章のカメラで使う) ---
class _A(dict):
    def __missing__(s,k): M,l=cams.matrix(int(k)); s[k]=[M,l]; return s[k]
import types; src=open('warp.py').read().replace("from keys_list import CUTS,keys","").replace("A=json.load(open('k/all.json'))",""); warp=types.ModuleType('w'); warp.__dict__['A']=_A(); exec(src,warp.__dict__)
K1=keys(); C={}
def L(f):
    if f not in C:
        for g_ in [g_ for g_ in C if g_<f-8]: del C[g_]
        C[f]=warp.load(f)
    return C[f]
def base(n):
    a=max(k for k in K1 if k<=n)
    if a==n: return L(n)[0]
    b=min(k for k in K1 if k>n); return warp.between(n,a,b,*L(a),*L(b))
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
def project(f,P,s=1):
    M,lens=cams.matrix(f); q=(np.linalg.inv(M)@np.c_[P,np.ones(len(P))].T).T; z=np.maximum(-q[:,2],.02); k=W*lens/36; return np.c_[q[:,0]/z*k+W/2,-q[:,1]/z*k+H/2],-q[:,2]
# --- 墨の神殿 ---
rng=np.random.default_rng(3); HH,WW=1080,1920; N1=cv2.GaussianBlur(rng.normal(0,1,(HH,WW)).astype(np.float32),(0,0),18); N1/=N1.std()
NW=cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(HH//8,WW//8)).astype(np.float32),(0,0),11),(WW,HH),interpolation=cv2.INTER_CUBIC); NW/=NW.std(); NS_=cv2.GaussianBlur(rng.normal(0,1,(HH,WW)).astype(np.float32),(0,0),sigmaX=26,sigmaY=1.3); NS_/=NS_.std()
def inkpass(path):
    e=OpenEXR.File(path); d={n.split('.',1)[1]:q.pixels for p in e.parts for n,q in p.channels.items()}; Z=np.minimum(d['Depth.Z'],2e4).astype(np.float32); N=np.stack([d['Normal.'+k] for k in 'XYZ'],-1).astype(np.float32); hz=d['Position.Z'].astype(np.float32); hx=d['Position.X'].astype(np.float32); b=(Z<1e4).astype(np.float32); iz=1/Z
    lap=lambda a:np.maximum(np.abs(np.roll(a,1,0)+np.roll(a,-1,0)-2*a),np.abs(np.roll(a,1,1)+np.roll(a,-1,1)-2*a))
    ed=lap(iz)*Z; en=np.maximum(np.linalg.norm(N-np.roll(N,1,0),axis=-1),np.linalg.norm(N-np.roll(N,1,1),axis=-1)); L_=np.maximum(np.clip(ed/.02-.3,0,1),np.clip(en-.35,0,1)*.75)*b; sil=np.maximum(np.abs(b-np.roll(b,1,0)),np.abs(b-np.roll(b,1,1))); k=np.maximum(L_*.85,sil)
    for a in(k,sil,b): a[:2]=0; a[-2:]=0; a[:,:2]=0; a[:,-2:]=0
    hz=np.where(b>0,hz,cv2.dilate(np.where(b>0,hz,-99),np.ones((3,3)))); q=np.maximum(cv2.GaussianBlur(k,(0,0),.75)*1.5,cv2.GaussianBlur(sil,(0,0),1.4)*(1.0+.4*N1[:Z.shape[0],:Z.shape[1]] if Z.shape==(HH,WW) else 1.)); return np.clip(q,0,1),b,hz,hx
def down(a): return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
def ghost(im,path,top,gone=0.,seed=0,t=0.):
    """薄い紙の色を敷いて、墨の線を重ねる。top:この高さまで見せる。gone:0〜1で風に消える"""
    q,b,hz,hx=inkpass(path); ed=np.clip((top-hz)/2.2,0,1)*(hz>-50); tip=np.exp(-((top-hz)/1.0)**2)*b
    if gone>0:
        yy,xx=np.mgrid[0:HH,0:WW].astype(np.float32); fr=np.clip(gone*2.2-.62*xx/WW-.16*NW,0,1.25).astype(np.float32); amt=fr**1.7*210; s_=np.float32([[1,0,0],[0,1,0]])
        q,b,ed,tip=[cv2.remap(np.float32(a),np.float32(xx-amt),np.float32(yy+amt*.30+fr*7*np.sin(xx/95+t*2.2)),cv2.INTER_LINEAR) for a in(q,b,ed,tip)]; st=np.roll(NS_,int(t*160),1); k=np.clip((1.05-fr*1.25-.30*st*np.clip(fr*3,0,1))*1.6,0,1); q=q*k; b=b*k*np.clip(1-fr*1.1,0,1)   # 墨が、細い筋になって流れる
    q=down(q*ed); f=down(cv2.GaussianBlur(b*ed,(0,0),1.2)); blend(im,np.clip(f*.60,0,1),PAP); blend(im,q*.95,INK)
    g=np.clip(down(cv2.GaussianBlur(np.maximum(q.max()*0,tip*ed),(0,0),4))*.5,0,1)*(1 if top<50 else 0); blend(im,g,WHT)
# --- 1-4 の図 ---
def grain(im,seed,g=2.2): n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),.55); return im+(n/n.std()*g)[...,None]
FIG=None
def person(h,x,y):
    """立つ人の輪郭。高さhの画素、足元(x,y)"""
    R_=[(.010,0),(.075,0),(.080,.018),(.052,.045),(.066,.26),(.080,.44),(.088,.50),(.118,.47),(.130,.50),(.132,.62),(.126,.76),(.108,.812),(.050,.842),(.032,.855),(.032,.878),(.052,.905),(.057,.940),(.046,.978),(.020,.998),(0,1.)]
    P_=[(-a,b) for a,b in R_[::-1]]+[(-.006,.43),(.006,.43)]+R_; m_=np.array(P_); out=[]
    for i in range(len(m_)-1):      # なめらかな曲線にする
        p0,p1,p2,p3=m_[max(i-1,0)],m_[i],m_[i+1],m_[min(i+2,len(m_)-1)]
        for t in np.linspace(0,1,6)[:-1]: out.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return np.array([(x+a*h,y-b*h) for a,b in out])
def fig(n,u,T_):
    global FIG
    if FIG is None:
        q,b,hz,hx=inkpass('i/fig.exr'); FIG=(q.astype(np.float32),b.astype(np.float32),hz)
    q,b,hz=FIG; ppm=2560/128.; s0=.80+.028*ss(0,T_,u); im=np.tile(PAP,(H,W,1)); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); im*= (1-.055*np.clip(np.hypot((xx-W/2)/W*2,(yy-H/2)/H*1.5)-.5,0,1))[...,None]
    k=ppm*s0/2; gy=RY0+(RY1-RY0)*0; S_=(RY0-RY1)/50/k; k=(RY0-RY1)/50     # ものさしと同じ縮尺 1m=k画素
    sc=k/ppm*48/47.2; cx=820.; A=np.float32([[sc,0,cx-1280*sc],[0,sc,gy-(720+30*ppm)*sc]]); a=ss(0,.5,u); Q=cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.9)*1.5,A,(W,H),flags=cv2.INTER_AREA); Bm=cv2.warpAffine(b,A,(W,H),flags=cv2.INTER_LINEAR)
    up=np.clip(((gy-yy)/k),-1,60); cut=(yy<gy+.5); Q=np.clip(Q,0,1)*cut
    # ビル: 15階、1階あたり3.2m
    bx0,bw=300.,17*k; bu=48*ss(.7,2.3,u); fl=48/15; ps=[];pt=[]
    top=lambda h:gy-h*k
    if bu>.1:
        ps+=[[(bx0,gy),(bx0,top(bu)),(bx0+bw,top(bu)),(bx0+bw,gy)]]; ps+=[[(bx0+bw,gy),(bx0+bw+5*k,gy)]] ; ps+=[[(bx0+bw,top(bu)),(bx0+bw+5*k,top(bu)),(bx0+bw+5*k,gy)]]
        for i in range(15):
            z=i*fl
            if z>bu: break
            pt.append([(bx0,top(z)),(bx0+bw+5*k,top(z))])
            for j in range(7 if i else 3):
                w_=bw/7 if i else bw/3; x=bx0+w_*(j+.18); z1=min(bu,z+fl*.78); z0=z+fl*(.26 if i else .02)
                if z1>z0: pt.append([(x,top(z0)),(x,top(z1)),(x+w_*.64,top(z1)),(x+w_*.64,top(z0)),(x,top(z0))])
    wash=np.zeros((H,W),np.float32); cv2.rectangle(wash,(int(bx0+bw),int(top(bu))),(int(bx0+bw+5*k),int(gy)),.13,-1); blend(im,wash,INK)
    blend(im,Q*.93*a,INK); blend(im,np.maximum(lines(ps,1.7),lines(pt,.9)*.72)*.95,INK); blend(im,lines([[(120,gy),(1300,gy)]],1.6)*.9*a,INK)
    pa=ss(3.0,3.6,u); ph=1.7*k; px=bx0+bw+5*k+3.0*k
    if pa>0:
        m=np.zeros((H*4,W*4),np.uint8); cv2.fillPoly(m,[np.int32(person(ph,px,gy)*4)],255); blend(im,cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255*pa,RED); label(im,'人',18,px-15,gy-ph-33,pa,RED,600,False)
    d=ss(2.3,3.0,u); dash=[[(x,top(48)),(min(x+5,1000),top(48))] for x in np.arange(RX+16,RX+16+(1000-RX)*d,10)]; dash and blend(im,lines(dash,1.1)*.6,RED)
    ruler(im,48+(.0),a,True); label(im,'48m',26,RX+22,top(48)-40,a,RED,700,False)
    label(im,'15階建てのビル',20,bx0-4,gy+10,ss(1.4,2.,u),INK,600,False); label(im,'言い伝えの神殿',20,800,gy+10,a*ss(.3,.9,u),INK,600,False)
    z=1+.018*u/T_; im=cv2.warpAffine(im,np.float32([[z,0,(1-z)*640],[0,z,(1-z)*400]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(grain(im,n)+.5,0,255)
def cap(im,tx,a,y=640): label(im,tx,21,112,y,a)
def column(im,f,h,a):
    """赤い丸から立ち上がる、3本1組の柱の輪郭"""
    th=np.linspace(0,2*math.pi,49); LR=.675; c=[(.78*math.cos(math.radians(90+120*k)),-43+.78*math.sin(math.radians(90+120*k))) for k in range(3)]; ps=[];pt=[]; cp=np.array(cams.cam(f)[0]); fill=np.zeros((H*2,W*2),np.uint8)
    # 外から見える部分だけを描く: ほかの丸太の内側と、向こう側を除く
    def vis(x,y,i): return all((x-cx)**2+(y-cy)**2>=(LR-.004)**2 for j,(cx,cy) in enumerate(c) if j!=i)
    def hid(x,y,z):   # 上の面より下で、手前の丸太に隠れるか
        d=np.array([x,y])-cp[:2]; Ld=np.hypot(*d); d/=Ld
        for cx,cy in c:
            e=np.array([cx,cy])-cp[:2]; t=e@d; q=abs(e[0]*d[1]-e[1]*d[0])
            if q<LR-.01 and t-math.sqrt(LR**2-q*q)<Ld-.03: return True
        return False
    for i,(cx,cy) in enumerate(c):
        ring=np.c_[cx+LR*np.cos(th),cy+LR*np.sin(th),np.full(49,h)]; p,_=project(f,ring); cv2.fillPoly(fill,[np.int32(p*2)],255); ps.append(p)
        lo=ring.copy(); lo[:,2]=.05; pl,_=project(f,lo); run=[]
        for q,(x,y,_) in zip(pl,lo):
            if hid(x,y,0): 
                if len(run)>1: ps.append(np.array(run))
                run=[]
            else: run.append(q)
        if len(run)>1: ps.append(np.array(run))
        hull=cv2.convexHull(np.r_[p,pl].astype(np.float32))[:,0]; cv2.fillPoly(fill,[np.int32(hull*2)],255)
        e=np.array([cx,cy])-cp[:2]; Ld=np.hypot(*e); al=math.asin(LR/Ld); b0=math.atan2(e[1],e[0]); tl=math.sqrt(Ld**2-LR**2)
        for s in(-1,1):
            x,y=cp[0]+tl*math.cos(b0+s*al),cp[1]+tl*math.sin(b0+s*al)
            if not any(j!=i and ((x-qx)**2+(y-qy)**2<LR**2) for j,(qx,qy) in enumerate(c)) and not hid(x,y,0): ps.append(project(f,np.array([(x,y,.05),(x,y,h)]))[0])
        for k in range(0,48,4):
            x,y=cx+LR*math.cos(th[k]),cy+LR*math.sin(th[k])
            if not hid(x,y,0): pt.append(project(f,np.array([(x,y,.05),(x,y,h)]))[0])
    fl=cv2.resize(fill,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; blend(im,fl*.20*a,WHT); m=lines(ps,1.9); m2=lines(pt,.9); shad(im,m,.4*a); blend(im,cv2.GaussianBlur(m,(0,0),5)*.5*a,WHT); blend(im,m2*.35*a,WHT); blend(im,m*a,WHT)
def standing(im,f,a):
    if a<=0: return
    g_,_=project(f,np.array([(2.45,-43.35,.0),(2.45,-43.35,1.7)])); h=g_[0,1]-g_[1,1]; P_=person(h,*g_[0]); m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[np.int32(P_*2)],255); fl=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; blend(im,fl*.28*a,WHT); m=lines([P_],1.8); shad(im,m,.4*a); blend(im,m*a,WHT)
def frame(n):
    p,yw,pt_,lens,k,u=cams.cam(n) if not CUT['1-4'][0]<=n<CUT['1-4'][1] else (0,0,0,0,'1-4',(n-CUT['1-4'][0])/FPS); a_,b_=CUT[k]; T_=(b_-a_)/FPS
    if k=='1-4': return fig(n,u,T_).astype(np.uint8)
    if k=='1-8' and u>=SOIL:
        e=OpenEXR.File(f's/{n:04d}.exr').channels(); im=film(np.ascontiguousarray(e['RGBA' if 'RGBA' in e else 'RGB'].pixels[...,:3]).astype(np.float32),n,exp=.6,vig=.55,sat=.62).astype(np.float32); v=(u-SOIL)/(T_-SOIL); h=v*(1.7-.7*v); ruler(im,-1.3*h,1-ss(T_-.9,T_-.2,u)); im*=ss(-.10,.55,u-SOIL)*(1-.96*ss(T_-.8,T_,u)); return np.clip(im+.5,0,255).astype(np.uint8)
    if k=='1-8' and u>=5.12: return np.zeros((H,W,3),np.uint8)
    im=film(base(n),n,exp=.48,bloom=.22,con=1.18,sat=1.15,vig=.30).astype(np.float32)
    if k=='1-1':
        t1=SPL/FPS
        if n<SPL: q=ss(.7,1.2,u)*(1-ss(t1-.45,t1-.05,u)); cap(im,'出雲大社　神楽殿の大しめ縄',q,632); label(im,'長さ 約13.6m、重さ 約5.2トン',16,112,672,.92*q); im*=ss(-.3,.6,u)
        else: v=u-t1; q=ss(.3,.8,v)*(1-ss(T_-.6,T_-.1,u)); ruler(im,0,ss(.3,1.,v)); cap(im,'拝殿',q,632); label(im,'公開資料と写真をもとにした再現CG',14,112,674,.85*q)
    if k=='1-2': ruler(im,24*ss(.9,3.0,u),1,lab='24m',la=ss(2.8,3.2,u)); cap(im,'高さ 24m',ss(1.9,2.4,u)); cap(im,'　　　　　1744年',ss(3.5,4.,u))
    if k=='1-3':
        r=.8+2.4; top=50.5*(ss(.9,4.9,u)*.35+.65*np.clip((u-.9)/4.0,0,1)); ghost(im,f'i/{n:04d}.exr',top if u>.9 else -90); v=max(24,min(48,top)) if u>.9 else 24; ruler(im,v,1,lab='48m' if v>=47.9 else '24m',la=1 if v<24.5 else ss(4.7,5.2,u)); cap(im,'言い伝えの高さ',ss(4.6,5.1,u))
    if k=='1-5':
        g_=np.clip((u-1.2)/3.6,0,1)
        if g_<1: ghost(im,f'i/{n:04d}.exr',60,g_,t=u)
        ruler(im,48,1-ss(3.4,4.4,u),num=1-ss(1.6,2.6,u),lab='48m',la=1-ss(1.6,2.6,u))
    if k=='1-6': ruler(im,0,ss(.2,.9,u))
    if k=='1-7': column(im,n,.05+1.65*ss(1.0,3.4,u),ss(.6,1.1,u)); standing(im,n,ss(3.0,3.7,u)); ruler(im,0,1)
    if k=='1-8': ruler(im,0,1); im*=1-ss(4.72,5.12,u)
    return np.clip(im+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 1; os.makedirs('f',exist_ok=True); cv2.setNumThreads(1)
    for n in range(a,b,st): cv2.imwrite(f'f/{n:04d}.jpg',frame(n)[...,::-1],[1,97])
