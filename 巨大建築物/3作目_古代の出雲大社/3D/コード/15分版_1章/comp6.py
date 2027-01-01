import sys; sys.path[:0]=['/root/iz6','/root/iz5']; sys.path.append('/root/iz3')
"""テンポ版のコマを書く。 comp3.py 始め 終わり [飛ばし]"""
import sys,os,json,types,functools
from draw import *
import OpenEXR
from film import film
import edl
from edl import L as LN,END
cv2.setNumThreads(1); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# ---- 3D ----
HIT=[.55,1.15,1.75]; LEN={'A':96,'B':216,'C':132}; KC={}; CC={}; PRE='A'
def kl(p): return sorted(int(f[1:5]) for f in os.listdir('k') if f[0]==p and f.endswith('.exr') and 'tmp' not in f)
KL={}
def cam(p,f):
    if (p,f) not in KC:
        q=f'k/{p}{f:04d}.json'
        if os.path.exists(q): M,l=json.load(open(q)); r=(np.array(M),l)
        else:
            K=KL[p]; i=max(k for k in K if k<=f); j=min(k for k in K if k>f); (A_,l0),(B_,l1)=cam(p,i),cam(p,j); t=(f-i)/(j-i); M=A_*(1-t)+B_*t; U_,_,V_=np.linalg.svd(M[:3,:3]); M[:3,:3]=U_@V_; r=(M,l0+(l1-l0)*t)
        KC[p,f]=r
    return KC[p,f]
class _A(dict):
    def __missing__(s,k): return list(cam(PRE,int(k)))
wp=types.ModuleType('w'); wp.__dict__['A']=_A(); exec(open('warp.py').read().replace("from keys_list import CUTS,keys","").replace("A=json.load(open('k/all.json'))","").replace("f'k/{f:04d}.exr'","f'k/{f}.exr'"),wp.__dict__)
def KF(p,f):
    if (p,f) not in CC:
        for g in [g for g in CC if g[0]!=p or g[1]<f-10]: del CC[g]
        CC[p,f]=wp.load(f'{p}{f:04d}')
    return CC[p,f]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)).astype(np.float32)
def raw(p,n):
    global PRE; PRE=p
    if p not in KL: KL[p]=kl(p)
    a=max(k for k in KL[p] if k<=n)
    if a==n: return KF(p,n)
    b=min(k for k in KL[p] if k>n); return wp.between(n,a,b,*KF(p,a),*KF(p,b)),KF(p,a)[1]
def project(M,lens,P): q=(np.linalg.inv(M)@np.c_[np.array(P,float),np.ones(len(P))].T).T; z=np.maximum(-q[:,2],.02); k=W*lens/36; return np.c_[q[:,0]/z*k+W/2,-q[:,1]/z*k+H/2]
def r3d(p,n,seed):
    I,Z=raw(p,n); u=n/24
    if p=='A': f=np.exp(-np.clip(Z-9.5,0,200)/9)[...,None]; I=I*f+np.array([.010,.012,.018],np.float32)*(1-f); g=(.35,1.0,1.22)
    if p=='B': f=np.exp(-np.clip(Z-22,0,300)/16)[...,None]; I=I*f+np.array([.008,.011,.018],np.float32)*(1-f); g=(.35,.92,1.16)
    if p=='C': f=np.exp(-np.clip(Z-7,0,300)/12)[...,None]; I=I*f+np.array([.62,.66,.68],np.float32)*(1-f); g=(.10,.95,1.12)
    if p=='H': return film(I,seed,exp=.48,bloom=.22,con=1.18,sat=1.15,vig=.30).astype(np.float32)
    im=film(I,seed,exp=g[0],bloom=.22,con=g[2],sat=g[1],vig=.42,grain=.013).astype(np.float32)
    if p=='A':      # 輪が締まる瞬間の火花
        M,l=cam(p,n)
        for i,h in enumerate(HIT):
            t=u-h
            if not -.001<=t<.55: continue
            r=np.random.default_rng(40+i); m=np.zeros((H,W),np.uint8)
            for _ in range(70):
                a=r.uniform(-2.7,-.4); life=r.uniform(.15,.52)
                if t>life: continue
                b=np.array([1.35*math.cos(a),1.25*math.sin(a),[.95,2.05,3.15][i]]); v=np.array([math.cos(a)*r.uniform(1,4.5),math.sin(a)*r.uniform(1,4.5),r.uniform(-.5,3.5)]); w=lambda s:b+v*s+np.array([0,0,-4.9*s*s]); q=project(M,l,[w(max(0,t-.030)),w(t+.004)]); cv2.line(m,tuple(np.int32(q[0]*16)),tuple(np.int32(q[1]*16)),int(255*(1-t/life)**.5),2,cv2.LINE_AA,4)
            m=m.astype(np.float32)/255; gl=cv2.GaussianBlur(m,(0,0),7)*3; im=im+(m[...,None]*np.array([255,226,170],np.float32)+gl[...,None]*np.array([190,90,28],np.float32)); im=im*(1+.35*max(0,1-t/.09))
    return im
# ---- 描き起こした図 ----
CW,CH=1500,2300; SP=330; BR=104; SR_=BR*.464; SO=BR*.536; GX=[420,750,1080]; GY=[330,660,990]; TH=np.linspace(-np.pi/2,1.5*np.pi,121)
FOUND={(1,2):0,(1,1):1,(2,2):2}
@functools.lru_cache(None)
def sheet():
    """紙、線の濃さ、線の順番"""
    r=np.random.default_rng(8); n=lambda s:cv2.resize(r.normal(0,1,(int(CH/s)+2,int(CW/s)+2)).astype(np.float32),(CW,CH),interpolation=cv2.INTER_CUBIC); t=.020*n(220)+.014*n(60)+.012*n(9)+.010*n(2); fib=cv2.GaussianBlur(r.normal(0,1,(CH,CW)).astype(np.float32),(0,0),sigmaX=9,sigmaY=.7); t+=.012*fib/fib.std()
    Y,X=np.mgrid[0:CH,0:CW].astype(np.float32); e=np.minimum(np.minimum(X,CW-X),np.minimum(Y,CH-Y)); t-=.20*np.exp(-e/55)
    for fx in (500,1000): t-=.05*np.exp(-((X-fx)/3.)**2)-.03*np.exp(-((X-fx-6)/4.)**2)
    for fy in (575,1150,1725): t-=.05*np.exp(-((Y-fy)/3.)**2)-.03*np.exp(-((Y-fy-6)/4.)**2)
    pap=np.array([214,193,152],np.float32)*(1+t)[...,None]; ink=np.zeros((CH,CW),np.uint8); od=np.full((CH,CW),9.,np.float32); rr=np.random.default_rng(3)
    def poly(p,w,t0,t1):
        p=np.asarray(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; N=max(2,int(d[-1]/7)); s=np.linspace(0,d[-1],N); q=np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]; ph=rr.uniform(0,6,4); q+=np.c_[1.3*np.sin(s/60+ph[0])+.6*np.sin(s/17+ph[1]),1.3*np.sin(s/55+ph[2])+.6*np.sin(s/19+ph[3])]
        for i in range(N-1): ww=w*(1+.22*math.sin(s[i]/38+ph[0])); a,b=tuple(np.int32(q[i]*16)),tuple(np.int32(q[i+1]*16)); cv2.line(ink,a,b,235,max(1,round(ww)),cv2.LINE_AA,4); m=t0+(t1-t0)*i/N; cv2.line(od,a,b,float(m),max(1,round(ww))+3,8,4)
    circ=lambda cx,cy,r:np.c_[cx+r*np.cos(TH),cy+r*np.sin(TH)]
    for i,y in enumerate(GY):
        for s in(-20,20): 
            for a,b in((GX[0]+BR,GX[1]-BR),(GX[1]+BR,GX[2]-BR)): poly([(a,y+s),(b,y+s)],3,.02+.05*i,.12+.05*i)
    for i,x in enumerate(GX):
        for s in(-20,20):
            for a,b in((GY[0]+BR,GY[1]-BR),(GY[1]+BR,GY[2]-BR)): poly([(x+s,a),(x+s,b)],3,.10+.05*i,.2+.05*i)
    k=0
    for j in range(3):
        for i in range(3):
            poly(circ(GX[i],GY[j],BR),6,.18+.05*k,.30+.05*k)
            for q in range(3): a=math.radians(-90+120*q); poly(circ(GX[i]+SO*math.cos(a),GY[j]+SO*math.sin(a),SR_-2),4,.36+.045*k+.03*q,.44+.045*k+.03*q)
            k+=1
    for x in(665,835): poly([(x,990+BR+20),(x,2140)],5,.62,.92)
    for i in range(34): y=1130+i*30; poly([(668,y),(832,y)],2.5,.64+.008*i,.68+.008*i)
    poly([(655,2140),(845,2140)],5,.92,.96)
    for i,ch in enumerate('引橋長一町'): m=line(ch,96,700); m=(np.clip(m,0,1)*235).astype(np.uint8); x,y=900,1360+i*112; h,w=m.shape; ink[y:y+h,x:x+w]=np.maximum(ink[y:y+h,x:x+w],m); od[y:y+h,x:x+w]=np.minimum(od[y:y+h,x:x+w],.80+.03*i)
    return pap,cv2.GaussianBlur(ink.astype(np.float32)/255,(0,0),.8)*(1-.18*np.clip(n(4),0,1)),od
@functools.lru_cache(None)
def desk(): r=np.random.default_rng(2); g=cv2.resize(r.normal(0,1,(90,8)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); return np.array([34,24,17],np.float32)*(1+.22*g)[...,None]
def view(cx,cy,z,rot=0.,at=(W/2,H/2)): c,s=z*math.cos(rot),z*math.sin(rot); return np.float32([[c,-s,at[0]-c*cx+s*cy],[s,c,at[1]-s*cx-c*cy]])
def tp(M,p): return np.asarray(p)@M[:,:2].T+M[:,2]
def paperview(M,t=9.,bg=None,marks=None):
    """図を、カメラMから見る。tまでに引かれた線だけを出す"""
    pap,ink,od=sheet(); z=math.hypot(M[0,0],M[1,0]); fl=cv2.INTER_AREA if z<.6 else cv2.INTER_LINEAR; a=ink*np.clip((t-od)/.03,0,1) if t<2 else ink; P=pap*(1-a[...,None]*.92)+np.array([30,24,22],np.float32)*a[...,None]*.92
    if marks: marks(P)
    if z<.8: s=.5; P=cv2.resize(P,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); M=M.copy(); M[:,:2]*=2
    o=cv2.warpAffine(P,M,(W,H),flags=cv2.INTER_LINEAR); al=cv2.warpAffine(np.ones(P.shape[:2],np.float32),M,(W,H)); b=desk() if bg is None else bg; sh=cv2.GaussianBlur(cv2.warpAffine(al,np.float32([[1,0,10],[0,1,16]]),(W,H)),(0,0),16); im=b*(1-.6*sh[...,None]); im=im*(1-al[...,None])+o*al[...,None]
    d=np.hypot((xx-W*.42)/W*1.7,(yy-H*.40)/H*1.3); L_=1.14-.62*np.clip(d,0,1.2)**1.7; return im*(L_[...,None]*np.array([1.03,.985,.90],np.float32))
def fillc(P,cx,cy,r,a,col=(176,44,30)):
    if a<=0: return
    x0,x1,y0,y1=int(cx-r-3),int(cx+r+4),int(cy-r-3),int(cy+r+4); m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.circle(m,(int((cx-x0)*16),int((cy-y0)*16)),int(r*16),255,-1,cv2.LINE_AA,4); m=m[...,None].astype(np.float32)/255*a; P[y0:y1,x0:x1]*=(1-m)+m*np.array(col,np.float32)/np.array([200,178,140],np.float32)
# ---- 発掘された柱(真上) ----
@functools.lru_cache(None)
def pitstill():
    e=OpenEXR.File('/root/iz2/k/1618.exr'); I={n:q.pixels for p in e.parts for n,q in p.channels.items()}['ViewLayer.Combined'][...,:3].astype(np.float32); return film(I,7,exp=.42,bloom=.2,con=1.16,sat=.95,vig=.2,grain=.0).astype(np.float32)
PM,PL=json.load(open('/root/iz2/k/1618.json')); PM=np.array(PM)
BUN={(1,2):(0,0),(1,1):(0,6.1),(2,2):(7.3,0),(0,2):(-7.3,0),(0,1):(-7.3,6.1),(2,1):(7.3,6.1),(0,0):(-7.3,12.2),(1,0):(0,12.2),(2,0):(7.3,12.2)}
def zoomed(im,z,c=(W/2,H/2),at=None): at=at or (W/2,H/2); return cv2.warpAffine(im,np.float32([[z,0,at[0]-z*c[0]],[0,z,at[1]-z*c[1]]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
PC=project(PM,PL,[(*BUN[1,2],-1.3)])[0]
def rings(M2,off=(0,0),only=None):
    """図の線を、発掘現場の座標に置く"""
    ps=[]
    for k,(x,y) in BUN.items():
        if only and k not in only: continue
        ps.append([(x+1.62*math.cos(a),y+1.62*math.sin(a),-1.3) for a in TH])
        for q in range(3): b=math.radians(90+120*q); ps.append([(x+.78*math.cos(b)+.70*math.cos(a),y+.78*math.sin(b)+.70*math.sin(a),-1.3) for a in TH])
    if not only:
        for i in range(3):
            x=(-7.3,0,7.3)[i]; y=(0,6.1,12.2)[i]
            for s in(-.3,.3): ps+=[[(x+s,-0+1.62,-1.3),(x+s,6.1-1.62,-1.3)],[(x+s,6.1+1.62,-1.3),(x+s,12.2-1.62,-1.3)],[(-7.3+1.62,y+s,-1.3),(-1.62,y+s,-1.3)],[(1.62,y+s,-1.3),(7.3-1.62,y+s,-1.3)]]
    return [tp(M2,project(PM,PL,p)+np.array(off)) for p in ps]
def glow(im,ps,a,w=3.2,col=(255,120,86)):
    m=lines(ps,w); g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3),(W,H)); im*=1-.35*a*g[...,None].clip(0,1); im+=(g*1.1*a)[...,None]*np.array(col,np.float32)*.55; blend(im,m*a,np.array([255,214,196],np.float32))
eo=lambda x:1-(1-min(1,max(0,x)))**3
def g_pit(p,u,n,s): return zoomed(pitstill(),1.02+.45*p,(W/2+(PC[0]-W/2)*p,H/2+(PC[1]-H/2)*p))
def g_sheet(p,u,n,s):
    b=zoomed(pitstill(),1.18+.05*p,(W/2+(PC[0]-W/2)*.35,H/2+(PC[1]-H/2)*.35)); e=eo(u/.42); k=ss(.75,2.6,u); b*=1-.45*e; cx,cy=750,660+40*(1-k); return paperview(view(cx,cy,.50+.42*k,-.10*(1-k)+.5*(1-e),(W/2-60*k+500*(1-e),H/2+900*(1-e)-40*k)),bg=b)
def g_draw(p,u,n,s):
    k=ss(0,2.0,u); im=paperview(view(520+230*k,430+270*k,1.55-.87*k,.03*(1-k),(W/2-185*k,H/2)),t=.04+1.05*min(1,u/2.1))
    a=ss(1.05,1.3,u); c=np.array([248,234,204],np.float32)
    for i,ch in enumerate('金輪御造営差図'): label(im,ch,62,1064,86+i*72,ss(1.0+.07*i,1.2+.07*i,u),c,800)
    for i,ch in enumerate('かなわごぞうえいさしず'): label(im,ch,20,1156,110+i*42,ss(1.5,1.7,u),c,600)
    label(im,'本作の描き起こし',19,1010,640,ss(1.5,1.7,u),c,600); return im
def g_nine(p,u,n,s):
    c=min(9,int(u/.135)+1); o=[(i,j) for j in range(3) for i in range(3)]
    def mk(P):
        for q in range(c): fillc(P,GX[o[q][0]],GY[o[q][1]],BR,.55 if q<c-1 or c==9 else .8)
    im=paperview(view(750,690,.70+.02*p,0,(W/2-180,H/2)),marks=mk); f=(u/.135)%1 if c<9 else min(1,(u-8*.135)/.2); big(im,str(c),230,1130,340,1+.18*(1-min(1,f*2)),1,np.array([238,92,66],np.float32),BLK); return im
def g_three(p,u,n,s):
    k=ss(0,.62,u); cx,cy=750,660
    def mk(P):
        for i in range(3):
            for j in range(3):
                for q in range(3): a=math.radians(-90+120*q); fillc(P,GX[i]+SO*math.cos(a),GY[j]+SO*math.sin(a),SR_-2,.72*ss(.45+.2*q,.6+.2*q,u))
    return paperview(view(cx,cy,.72+2.0*k+.10*p,.05*k,(W/2-180-60*k,H/2)),marks=mk)
def g_over(p,u,n,s):
    im=zoomed(pitstill(),1.02+.03*p); z=1.02+.03*p; M2=np.float32([[z,0,W/2-z*W/2],[0,z,H/2-z*H/2]]); k=eo((u-.25)/.75); glow(im,rings(M2,(300*(1-k),-190*(1-k))),ss(0,.2,u)*(.55+.45*k)); f=max(0,1-abs(u-.98)/.16); return im*(1+.35*f)
def g_over2(p,u,n,s):
    z=1.9+.25*p; c=PC; at=(W/2,H/2-60); im=zoomed(pitstill(),z,c,at); M2=np.float32([[z,0,at[0]-z*c[0]],[0,z,at[1]-z*c[1]]]); glow(im,rings(M2,only=[(1,2),(1,1),(2,2)]),.75+.25*math.sin(u*7),3.6); return im
def g_down(p,u,n,s): k=ss(.3,3.2,u); return paperview(view(750,690+960*k,.78+.22*k,.0,(W/2-160*k,H/2)))
def g_hiki(p,u,n,s):
    im=paperview(view(900,1620,.90+.06*p,.0,(W/2-40,H/2))); M=view(900,1620,.90+.06*p,.0,(W/2-40,H/2)); t=np.linspace(-1.7,-1.7+2*np.pi*ss(.1,.6,u)*1.02,160); q=tp(M,np.c_[960+105*np.cos(t)+4*np.sin(3*t),1656+335*np.sin(t)]); blend(im,lines([q],6)*.92,np.array([200,46,30],np.float32)); a=ss(.75,1.,u); label(im,'引橋',46,800,250,a,INK,700,False); label(im,'長さ 一町',62,800,318,a,np.array([176,40,28],np.float32),800,False); return im
def paper(): return np.tile(PAP,(H,W,1))*(1-.055*np.clip(np.hypot((xx-W/2)/W*2,(yy-H/2)/H*1.5)-.5,0,1))[...,None]
def g_long(p,u,n,s):
    """階段の長さを、新幹線とくらべる"""
    im=paper(); px=8.6; x0,Y=150.,470.; X=lambda m:x0+m*px; h=lambda m:Y-m*30.4/109*px; g=ss(.15,1.75,u); e=109*g; ps=[[(90,Y),(1230,Y)]]; th=[]
    ps+=[[(X(0),h(0)),(X(e),h(e))],[(X(0),h(0)-9),(X(e),h(e)-9)]]
    for m in np.arange(0,e,1.6): th.append([(X(m),h(m)),(X(m),h(m)-9)])
    for m in np.arange(8,e,9): th+=[[(X(m)-3,h(m)),(X(m)-3,Y)],[(X(m)+3,h(m)),(X(m)+3,Y)]]
    a=ss(1.6,1.9,u)
    blend(im,np.maximum(lines(ps,2.6),lines(th,1.3)*.75),INK)
    if a>0:
        b=X(109); f=h(109); q=[[(b+d,f),(b+d,Y)] for d in range(4,108,17)]+[[(b-2,f),(b+112,f)],[(b-2,f-6),(b+112,f-6)],[(b+14,f-6),(b+14,f-54)],[(b+96,f-6),(b+96,f-54)],[(b-4,f-50),(b+55,f-112),(b+114,f-50),(b-4,f-50)],[(b+42,f-98),(b+72,f-134)],[(b+68,f-98),(b+38,f-134)]]; blend(im,lines(q,2.2)*a,INK)
    d=Y+34; blend(im,lines([[(X(0),d),(X(e),d)],[(X(0),d-9),(X(0),d+9)],[(X(e),d-9),(X(e),d+9)]],2.6),RED); big(im,f'{int(round(e))}m',104,520,205,1+.10*max(0,1-abs(u-1.8)/.15),1,RED,PAP)
    for i in range(4):      # 1両 約25m
        k=eo((u-1.85-.16*i)/.22)
        if k<=0: continue
        a0,a1=X(25*i)+2,X(25*i+25)-2; y0=Y+66-26*(1-k); y1=y0+46; body=[(a0,y1),(a0,y0+6),(a0+6,y0),(a1-6,y0),(a1,y0+6),(a1,y1),(a0,y1)] if i<3 else [(a0,y1),(a0,y0+6),(a0+6,y0),(a1-95,y0),(a1-40,y0+20),(a1,y1-8),(a1-4,y1),(a0,y1)]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(body)],255,cv2.LINE_AA); blend(im,m.astype(np.float32)/255*k,np.array([250,249,245],np.float32)); w_=[[(q,y0+13),(q+9,y0+13),(q+9,y0+22),(q,y0+22),(q,y0+13)] for q in np.arange(a0+14,a1-(16 if i<3 else 100),17)]; blend(im,lines([body],2.)*k,INK); blend(im,lines(w_,1.3)*k,INK); blend(im,lines([[(a0,y1-12),(a1-(0 if i<3 else 12),y1-12)]],3.4)*k,np.array([40,84,150],np.float32))
    label(im,'新幹線 4両（約100m）より長い',30,X(0),Y+130,ss(2.45,2.65,u),INK,700,False); return im

# ---- 答えを言わないテンポ版の、新しい絵 ----
import look3 as LK
jp=lambda d,k:cv2.imread(f'{d}{int(k):04d}.jpg')[...,::-1].astype(np.float32)
@functools.lru_cache(8)
def ex(p,s=1): I,a,Z=LK.load(p); return (I,a,Z) if a.shape[1]<=1280 else tuple(cv2.resize(x,(1408,792),interpolation=cv2.INTER_AREA) for x in(I,a,Z))
def crop(im,z,cx,cy):
    """大きめの絵から、ゆっくり寄る"""
    h,w=im.shape[:2]; s=W/w*z; return cv2.warpAffine(im,np.float32([[s,0,W/2-s*cx*w],[0,s,H/2-s*cy*h]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
@functools.lru_cache(None)
def nz(seed,s): r=np.random.default_rng(seed); return sum(cv2.resize(r.normal(0,1,(int(H/q)+3,int(W/q)+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for q,w in((s,1.),(s/2.7,.6),(s/7,.4),(s/18,.25)))/1.3
@functools.lru_cache(None)
def inkof():
    a=jp(edl.z,762); m=np.clip((225-a.mean(-1))/170,0,1); return m*sm(300,390,xx)      # 冒頭で描いた線画。左のものさしは消す
def g_fade(p,u,n,s):
    """神殿が墨の線になり、粒になって消えていく"""
    a=jp(edl.z,min(762,706+u*54)); k=ss(.45,.85,u); m=inkof(); d=ss(1.15,2.7,u); q=nz(4,90); pa=paper()
    if k<1: w=sm(300,390,xx)[...,None]; q2=ss(.15,.8,u); return a*w+(jp(edl.z,704)*(1-q2)+pa*q2)*(1-w)
    e=np.clip((q-(-2.2+4.6*d))/.5,0,1); mx=cv2.remap(m,xx-60*d*(1-e)*nz(6,60),yy+70*d*(1-e)*(1+.5*nz(7,60)),cv2.INTER_LINEAR); gr=np.clip((nz(8,4)-.2-1.1*d)*1.6,0,1); mm=np.clip(mx*(e+(1-e)*gr*(1-d)),0,1)*.92; return pa*(1-mm[...,None])+INK*mm[...,None]
def g_cloud(p,u,n,s):
    a=jp(edl.a1,1118); t=LK.noise(21,H,W,.45,.55,-.13*u,.02*u,1.9); k=np.clip((t+.15)/.8,0,1); k=cv2.GaussianBlur(k,(0,0),14)*ss(0,.5,u)*np.clip((yy/H-.16)*3,.25,1); return a*(1-k[...,None]*np.array([.66,.62,.54],np.float32))
def g_map(p,u,n,s):      # 大きな丸の線だけ。中は描かない
    def mk(P):
        pap=sheet()[0]
        for x in GX:
            for y in GY: m=np.zeros((CH,CW),np.uint8); cv2.circle(m,(x,y),BR-9,255,-1,cv2.LINE_AA); y0,y1,x0,x1=y-BR,y+BR,x-BR,x+BR; q=m[y0:y1,x0:x1,None]/255.; P[y0:y1,x0:x1]=P[y0:y1,x0:x1]*(1-q)+pap[y0:y1,x0:x1]*q
    return paperview(view(690+70*p,600+70*p,1.12-.16*p,-.07+.05*p,(W/2-60,H/2)),marks=mk)
def brush(im,x0,y0,x1,y1,w,k,seed,col=INK):
    """かすれた太い筆の、ひとはけ"""
    if k<=0: return
    r=np.random.default_rng(seed); m=np.zeros((H,W),np.float32); L_=math.hypot(x1-x0,y1-y0); n_=int(w/1.1); dx,dy=(x1-x0)/L_,(y1-y0)/L_
    for i in range(n_):
        o=(i/(n_-1)-.5)*w; e=(1-abs(o/w*2)**3); s0=-r.uniform(0,.05)*L_*e; en=L_*(k*(1+r.uniform(-.03,.05)*e)); f=r.uniform(.62,1.); a=(x0+dx*s0-dy*o,y0+dy*s0+dx*o+2*math.sin(i)); b=(x0+dx*en-dy*o,y0+dy*en+dx*o); cv2.line(m,(int(a[0]*8),int(a[1]*8)),(int(b[0]*8),int(b[1]*8)),float(f),4,cv2.LINE_AA,3)
    q=np.clip(1.25+.5*nz(12,30)-(.9*np.clip(((xx-x0)*dx+(yy-y0)*dy)/L_-.55,0,1)),0,1); m=cv2.GaussianBlur(m,(0,0),.9)*np.clip(q,.86,1); blend(im,np.clip(m*1.25,0,1)*.985,col)
def g_blot(p,u,n,s):
    M=view(930,1590,.98+.10*p,.02,(W/2-130,H/2-40)); im=paperview(M); c=[tp(M,[948,1360+i*112+48]) for i in range(5)]      # 引 橋 長 一 町
    for j,(a,b) in enumerate(((0,1),(3,4))): d=c[b]-c[a]; h_=np.hypot(*d)/1.; e=d/h_; A_,B_=c[a]-e*62,c[b]+e*62; brush(im,A_[0],A_[1],B_[0],B_[1],118,ss(.02+.24*j,.24+.24*j,u),50+j)
    return im
def g_far(p,u,n,s):
    im=paper(); g=u**1.7*620+90*u; Y0=430; X=lambda m:170+m-max(0,g-760); r=[]
    end=X(g); x0=X(0); blend(im,lines([[(x0,Y0),(end,Y0)]],7),INK); tk=[]
    for m in range(0,int(g)+1,40): tk.append([(X(m),Y0-(24 if m%200==0 else 12)),(X(m),Y0)])
    tk and blend(im,lines(tk,2.4),INK); blend(im,lines([[(end-16,Y0-13),(end+4,Y0),(end-16,Y0+13)]],5),RED); v=max(0,g-760); hx=X(-60)
    if hx>-60: blend(im,lines([[(hx,Y0),(hx,Y0-52)],[(hx,Y0-40),(hx-13,Y0-22)],[(hx,Y0-40),(hx+13,Y0-22)],[(hx,Y0),(hx-10,Y0+30)],[(hx,Y0),(hx+10,Y0+30)]],3.2),INK); cv2.circle(im,(int(hx),Y0-62),10,INK.tolist(),-1,cv2.LINE_AA)
    return im
def g_raise(p,u,n,s): return LK.dawn(ex(f'r/a{min(59,int(round(u*24))):03d}.exr'),n,u)
def g_sea(p,u,n,s): return LK.seafog(ex(f'r/s{min(57,int(round(u*24))):03d}.exr'),n,u)
def g_moon(p,u,n,s): return crop(LK.night(ex('r/night.exr'),u,0,u,n,MOON=(.60,.52,.155)),1.0+.05*p,.5,.5)
def g_dust(p,u,n,s):
    im=crop(LK.night(ex('r/pillar.exr'),u,4.2,1.1+u*.5,n),1.12,.47,.48); k=max(0,1-u/.5)**2*9; return cv2.warpAffine(im,np.float32([[1,0,k*math.sin(u*71)],[0,1,k*math.cos(u*57)]]),(W,H),borderMode=cv2.BORDER_REFLECT)*min(1,.0+max(0,u-.08)/.16)
def g_pole(p,u,n,s): return crop(LK.night(ex('r/pillar.exr'),u,4.2*(1-ss(-.1,1.5,u))**1.5,2.05+u*.5,n),1.12+.12*p,.47,.47)
def g_three3(p,u,n,s):
    im=np.zeros((H,W,3),np.float32)+np.array([13,13,15],np.float32); im+=np.exp(-(((xx-W/2)/520)**2+((yy-H/2)/300)**2))[...,None]*20; q=np.array([232,226,212],np.float32)
    for i,x in enumerate((340,640,940)): brush(im,x-104,H/2-6*(-1)**i,x+104,H/2+5*(-1)**i,196,ss(1.10+.17*i,1.24+.17*i,u),70+i,q)
    label(im,'ある歴史書の 3文字',30,506,560,ss(1.6,1.8,u),q,600,False); return im
FT=(0,.40,.80,1.2,1.6)
def g_five(p,u,n,s):
    i=sum(u>=q for q in FT)-1; v=u-FT[i]; im=crop(LK.dusk(ex(f'r/h{(1,3,4,2,5)[i]}.exr'),n,u),1.10+.035*max(0,1-v/.14)**2+.03*p,.46,.47); big(im,'■■m',120,980,190,1+.22*max(0,1-v/.12),1,np.array([255,252,244],np.float32),BLK); label(im,f'復元 {i+1}',34,905,268,1.,WHT,700)
    label(im,'形はイメージ',21,112,664,1.); return im
BK=[('five',3.,1),('three3',2.4,1),('pole',2.4,1),('sea',1.6,1),('raise',1.8,1),('map',1.,1),('cloud',1.2,1)]
def g_back(p,u,n,s):
    i=min(len(BK)-1,int(p*len(BK))); f=p*len(BK)-i; k,t,_=BK[i]; im=GF[k](.8,t-f*.25,n,s); return crop(im,1.12-.10*f,.5,.5)*(1+.5*max(0,1-f/.18))
def g_seven(p,u,n,s):
    im=np.zeros((H,W,3),np.float32)+np.array([14,14,16],np.float32); im+=np.exp(-(((xx-W/2)/620)**2+((yy-330)/260)**2))[...,None]*16
    for i in range(7):
        k=eo((u-.10-.13*i)/.25)
        if k<=0: continue
        x=640+(i-3)*150; m=np.zeros((H,W),np.uint8); cv2.circle(m,(int(x*16),int(330*16)),int(58*k*16),255,-1,cv2.LINE_AA,4); m=m.astype(np.float32)/255; g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),7),(W,H)); im+=g[...,None]*np.array([70,14,8],np.float32); blend(im,m*(.93+.07*nz(9,20)).clip(0,1),np.array([186,46,32],np.float32)); a=ss(.30+.13*i,.42+.13*i,u); q=bigm('？',70); a>0 and stamp(im,q,x-q.shape[1]/2,330-q.shape[0]/2,np.array([255,246,236],np.float32),a)
    a=ss(1.25,1.5,u); label(im,'七つの謎を、一つずつ解く',44,640-T('七つの謎を、一つずつ解く',44,700).shape[1]/2,480,a,np.array([246,240,228],np.float32),700,False); return im

# ---- 第1章: 国ゆずりの柱を、墨で描く ----
SH_=1800
@functools.lru_cache(None)
def wtex():
    r=np.random.default_rng(6); f=lambda sx,sy:(lambda q:q/q.std())(cv2.GaussianBlur(r.normal(0,1,(SH_,W)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy)); big=lambda s:(lambda q:q/q.std())(cv2.resize(r.normal(0,1,(int(SH_/s)+3,int(W/s)+3)).astype(np.float32),(W,SH_),interpolation=cv2.INTER_CUBIC)); return f(1.1,60),f(14,1.),big(160),big(46),big(9)
PIL=[(520,1615,.30),(762,1615,.30),(1004,1615,.30),(430,1650,.52),(690,1650,.52),(950,1650,.52),(330,1695,.94),(610,1695,.94),(890,1695,.94)]
WY,WX=np.mgrid[0:SH_,0:W].astype(np.float32)
@functools.lru_cache(None)
def wbase():
    """紙、遠い山、社の屋根、日"""
    v,hz_,b1,b2,b3=wtex(); im=np.tile(PAP,(SH_,W,1))*(1+.010*b2+.008*b3)[...,None]; r=np.random.default_rng(12)
    for k,(y0,am,de) in enumerate(((1330,70,.16),(1420,60,.24),(1500,44,.34))):
        q=sum(np.sin(WX[0]/W*2*np.pi*f+r.uniform(0,6))*am/f**.9 for f in(.7,1.3,2.1,3.7,6.1,11.)); d=np.clip((WY-(y0+q)[None])/5.,0,1)*np.exp(-np.clip(WY-(y0+q)[None],0,999)/(95+25*k)); d=d*de*(1+.25*b2).clip(.4,1.6); im=im*(1-d[...,None])+INK*d[...,None]
    g=np.clip((WY-1600)/110,0,1)*.16*(1+.4*hz_*.6).clip(.3,1.8); im=im*(1-g[...,None])+INK*g[...,None]
    s=np.clip((84-np.hypot(WX-1010,WY-215))/2.,0,1)*(.90+.05*b2+.03*b3).clip(.6,1); im=im*(1-s[...,None])+np.array([188,52,36],np.float32)*s[...,None]
    m=np.zeros((SH_,W),np.uint8); L_=lambda p,w,c=255:cv2.polylines(m,[np.int32(np.array(p)*16)],False,c,w,cv2.LINE_AA,4); cv=lambda a,b,s:[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+s*4*t*(1-t)) for t in np.linspace(0,1,24)]
    L_([(230,690),(1000,690)],30); L_([(250,640),(980,640)],9); L_([(250,665),(980,665)],7); [L_([(x,640),(x,690)],9) for x in range(262,985,72)]
    L_([(330,640),(330,470)],30); L_([(610,640),(610,250)],26); L_([(890,640),(890,470)],30); L_([(300,470),(920,470)],22); [L_([(345,y),(875,y)],5,150) for y in range(495,640,24)]
    L_(cv((610,205),(170,500),36),40); L_(cv((610,205),(1050,500),36),40); L_([(640,245),(440,20)],24); L_([(580,245),(780,20)],24); L_([(520,232),(700,232)],20)
    a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.)*(.90+.10*b3).clip(.55,1); im=im*(1-a[...,None]*.95)+INK*a[...,None]*.95; return im
def wpil(im,gr,wd,y0):
    """9本の柱。gr:それぞれの伸び(0〜1)、wd:太さ。y0から下のHだけを描く"""
    v,_,b1,b2,b3=wtex(); s_=slice(y0,y0+H); Y=WY[s_]; v=v[s_]; e=b3[s_]; x_=WX[0]
    for (x,yb,de),g in zip(PIL,gr):
        if g<=0: continue
        hw=wd*(.62+.38*de/.94); x0,x1=int(x-hw-12),int(x+hw+13); top=yb-(yb-690)*g; q=np.clip((hw*(1+.018*e[:,x0:x1]+.03*b2[s_][:,x0:x1])+.5*v[:,x0:x1]-np.abs(x_[x0:x1]-x))/1.6,0,1)*np.clip((Y[:,x0:x1]-top)/14+.4*v[:,x0:x1],0,1)*np.clip((yb-Y[:,x0:x1])/6,0,1)*(.86+.16*v[:,x0:x1]+.16*np.abs(x_[x0:x1]-x)/hw).clip(.35,1)*de; q=q[...,None]; im[:,x0:x1]=im[:,x0:x1]*(1-q)+INK*q
def wmist(im,u,y0,a=1.):
    t=LK.noise(33,H,W,.8,.45,-.018*u,y0/2600.,1.8); d=np.exp(-((np.arange(H)+y0-1010)/210.)**2)+.75*np.exp(-((np.arange(H)+y0-1560)/80.)**2); q=np.clip((.62+.42*t)*d[:,None],0,1)*a; q=q[...,None]; im[:]=im*(1-q)+np.array([240,236,227],np.float32)*q
def g_sumi(p,u,n,s):
    y0=1080; im=wbase()[y0:y0+H].copy(); wpil(im,[eo((u-3.0-.42*i)/1.15)*1.02 for i in(4,1,6,2,0,5,3,8,7)][:9],17,y0); wmist(im,u,y0,.8); im*=ss(-.2,.7,u); a=ss(.75,1.2,u)
    for i,ch in enumerate('古事記'): label(im,ch,66,1120,70+i*82,ss(.75+.12*i,1.1+.12*i,u),INK,800,False)
    for i,ch in enumerate('国ゆずり'): label(im,ch,34,1066,96+i*46,ss(1.3+.1*i,1.6+.1*i,u),np.array([172,44,30],np.float32),700,False)
    return im
def y1c(u): return int(round(1080*(1-ss(1.7,4.1,u))))
def g_sumi2(p,u,n,s):
    y0=y1c(u); im=wbase()[y0:y0+H].copy(); wpil(im,[1.02]*9,17+26*ss(.1,1.5,u),y0); wmist(im,8.5+u,y0,.8+.2*ss(1.5,3,u))
    for i,ch in enumerate('大きさは'): label(im,ch,62,1180,330+i*76,ss(3.6+.09*i,3.85+.09*i,u),INK,800,False)
    for i,ch in enumerate('約束'): label(im,ch,92,1070,420+i*108,ss(4.1+.15*i,4.3+.15*i,u),np.array([172,44,30],np.float32),800,False)
    return im
def g_back(p,u,n,s):
    a=g_sumi2(1.,6.75,n,s); b=jp(edl.a1,868+min(92,u*21)); k=ss(.55,2.5,u); w=np.clip((nz(4,90)*.35+.5-1.5+3.*k),0,1)[...,None]; return a*(1-w)+b*w
@functools.lru_cache(None)
def tmask():
    a=jp(edl.a1,744); m=np.clip((222-a.mean(-1))/165,0,1); m[:, :664]=0; m[:78]=0; m[(a[...,0]-a[...,2])>34]=0; m[611:]=0; ys=np.where(m[:,700:1180].max(1)>.5)[0]; return m,int(ys.min())
def g_three96(p,u,n,s):
    im=paper(); m,t0=tmask(); G_=628.; k=ss(1.1,2.7,u); z=1.72-.72*k; ax,ay=60.,G_; X=lambda x:ax+(x-ax)*z; Y=lambda h:G_-h*5.62*z
    def put(x0,hm,al,top=999.):
        sc=hm*5.62*z/(610-t0); M=np.float32([[sc,0,X(x0)-680*sc],[0,sc,G_-610*sc]]); q=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),.6 if sc<.7 else .3)*1.35,M,(W,H),flags=cv2.INTER_AREA).clip(0,1); q*=np.clip((yy-Y(top))/4,0,1); return q*al
    # いまの本殿(24m)
    x0=118; P=lambda x,h:(X(x0+x*5.62),Y(h)); ps=[[P(-8,0),P(-8,1),P(8,1),P(8,0)],[P(-7.4,5),P(7.4,5)],[P(-7.4,5.6),P(7.4,5.6)],[P(-7.4,5),P(-7.4,6.4),P(7.4,6.4),P(7.4,5)],[P(-5.6,5.6),P(-5.6,10.8),P(5.6,10.8),P(5.6,5.6)],[P(0,19.),P(-3.2,14.6),P(-6.4,12.),P(-9.3,10.9),P(-9.,10.),P(9.,10.),P(9.3,10.9),P(6.4,12.),P(3.2,14.6),P(0,19.)],[P(.6,18.4),P(-3.4,24)],[P(-.6,18.4),P(3.4,24)]]+[[P(x,1),P(x,5)] for x in(-5.6,-2.8,0,2.8,5.6)]; blend(im,lines(ps,1.7)*.95,INK)
    blend(im,put(222,48,.93),INK); g=ss(1.5,3.1,u); f=1-.62*ss(3.6,5.3,u)
    if g>0: blend(im,put(560,96,.90*f,96*1.02*g),INK)
    blend(im,lines([[(0,G_),(W,G_)]],1.8)*.9,INK)
    c=ss(2.9,4.6,u)
    if c>0: t=LK.noise(35,H,W,.75,.35,-.03*u,.1,1.75); q=np.clip((t*.55+.62)*np.exp(-((yy-250)/135)**2)*np.clip((xx-470)/170,0,1)*1.5,0,1)*c; blend(im,q,np.array([243,240,233],np.float32)); e=np.clip(cv2.GaussianBlur(q,(0,0),6)-cv2.GaussianBlur(np.roll(q,5,0),(0,0),6),0,1)*1.6; blend(im,e.clip(0,.35),np.array([120,124,130],np.float32))
    for x,h,t,w_,cs in((118,24,'24m','いま',0.),(222+66,48,'48m','言い伝え',0.),(560+132,96,'96m','さらに前の言い伝え',2.2)):
        a=ss(cs,cs+.4,u); label(im,t,(40 if h<96 else 84),X(x)-(38 if h<96 else -260),Y(h)-(66 if h<96 else -30),a,RED,800,False); label(im,w_,22,X(x)-(20 if h==24 else 44 if h==48 else -60),G_+14,a,INK,600,False)
    return im
GF={k[2:]:v for k,v in globals().items() if k.startswith('g_')}
# ---- 大きな文字 ----
@functools.lru_cache(64)
def bigm(tx,sz): return line(tx,sz,800,.02)
def big(im,tx,sz,cx,cy,sc,a,col,halo,sh=.9):
    m=np.pad(bigm(tx,sz),40); h,w=m.shape; z=sc; M=np.float32([[z,0,cx-z*w/2],[0,z,cy-z*h/2]]); x=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR); q=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); hl=np.clip(cv2.resize(cv2.GaussianBlur(q,(0,0),sz/22),(W,H))*1.9,0,1); wd=np.clip(cv2.resize(cv2.GaussianBlur(q,(0,0),sz/7),(W,H))*1.1,0,1); blend(im,np.maximum(hl*.72,wd*.42)*sh*a,halo); blend(im,x*a,col)
TONE={}
def telop(im,l,n):
    for i,t in enumerate(l['tl']):
        if not t['f0']<=n<t['f1']: continue
        u=n-t['f0']; k=(l['id'],i)
        if k not in TONE:
            m=bigm(t['s'],t['sz']); g=(frame_bg(l,min(l['n']-1,(t['f0']+t['f1'])//2)) if u!=(t['f1']-t['f0'])//2 else im); w=m.shape[1]//2; TONE[k]=float(np.median(g[max(0,int(t['y']-t['sz']*.5)):int(t['y']+t['sz']*.5),max(0,int(t['x']-w)):int(t['x']+w)]))
        br=TONE[k]>138 and t['c']!='X'; col=(RED if br else np.array([244,92,64],np.float32)) if t['c']=='R' else (INK if br else np.array([255,252,244],np.float32)); e=[1.42,1.22,1.09,1.02][u] if u<4 else 1+.035*(u-4)/80; sx=(0,5,-4,2)[u] if u<4 and t['h']==2 else 0
        big(im,t['s'],t['sz'],t['x']+sx,t['y'],e,min(1,.45+.3*u),col,np.array([240,236,226],np.float32) if br else np.array([8,9,11],np.float32))
def frame_bg(l,m):
    s=next(s for s in l['sh'] if s['f0']<=m<s['f1']); N=s['f1']-s['f0']; q=m-s['f0']; p=q/max(1,N-1); n=l['f0']+m
    if s['k']=='J':
        x=s['a']+(s['b']-s['a'])*p; i=int(x); w=x-i; f=lambda k:cv2.imread(f"{s['d']}{k:04d}.jpg")[...,::-1].astype(np.float32); im=f(i) if w<.04 or i>=max(s['a'],s['b']) else f(i)*(1-w)+f(i+1)*w      # 速さを変えた所は、となりのコマと混ぜて動きをなめらかにする
    elif s['k']=='R': im=r3d(s['d'],int(round(s['a']+(s['b']-s['a'])*p)),n)
    else:
        q_=s['a']+(s['b']-s['a'])*p if s['d']=='pit' else p; im=GF[s['d']](q_,q/24,n,s); im=im if s['d'] in('back','raise','sea','moon','dust','pole','five','back') else grain(im,n)
    z=s['z'][0]+(s['z'][1]-s['z'][0])*p
    if s['f0']>0 or l.get('hit'): z*=1+.045*max(0,1-q/5)**2      # 切りかわりの、小さな寄り
    if z>1.001: c=(W*s['c'][0],H*s['c'][1]); im=cv2.warpAffine(im,np.float32([[z,0,c[0]-z*c[0]],[0,z,c[1]-z*c[1]]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return im
def frame(n):
    l=edl.at(n); m=n-l['f0']; im=np.ascontiguousarray(frame_bg(l,m)); s=next(s for s in l['sh'] if s['f0']<=m<s['f1'])
    if l['id']=='1-3': cap(im,'いまの本殿　高さ24m',ss(.4,.9,m/24),632); label(im,'人は、大きさをくらべるためのもの',16,112,672,.92*ss(.6,1.1,m/24))
    if s['k']=='R' and s['d']=='H': pass
    elif s['k']=='R' or (s['k']=='G' and s['d'] in('raise','moon','dust','pole')) or (s['d']==edl.z and max(s['a'],s['b'])<=700): cap(im,'復元イメージ',1.,664)
    telop(im,l,m)
    if n<16: im*=ss(-2,15,n)      # 朝が明ける
    if n>=END-8: im*=max(0,1-(n-END+8)/6)
    return np.clip(im+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    # comp3.py 番号/全体の数 [R]: Rを付けると、3章の3Dの場面だけ
    i,m=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3] if len(sys.argv)>3 else ''; J_=[]
    for l in LN:
        for s in l['sh']:
            if (s['k']=='R')==bool(only) and (not only or s['d'] in only): J_+=[l['f0']+q for q in range(s['f0'],s['f1'])]
    k=len(J_); 
    for n in J_[k*i//m:k*(i+1)//m]: os.path.exists(f'f/{n:04d}.jpg') or cv2.imwrite(f'f/{n:04d}.jpg',frame(n)[...,::-1],[1,96])
