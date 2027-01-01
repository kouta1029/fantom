import sys; sys.path[:0]=['/root/iz10','/root/iz9','/root/iz8','/root/iz7','/root/iz6','/root/iz5']; sys.path.append('/root/iz3')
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
wp=types.ModuleType('w'); wp.__dict__['A']=_A(); exec(open('warp.py').read().replace("from keys_list import CUTS,keys","").replace("A=json.load(open('k/all.json'))","").replace("f'k/{f:04d}.exr'","f'k/{f}.exr'").replace("    z=np.minimum(z,1e5); k=(n-a)/(b-a)","    z=np.minimum(z,1e5); ZN[0]=zfix(z,h0); k=(n-a)/(b-a)").replace("def load(f):","ZN=[None]\ndef zfix(z,h):\n    z=cv2.medianBlur(z,3)\n    if h.any():\n        G=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x.astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),7),(W,H))\n        ok=~h; so=ok&(z<9e4); w=G(ok)+1e-6; ws=G(so)+1e-6; z=np.where(h&(ws/w>.5),G(np.where(so,z,0))/ws,z)\n    return z.astype(np.float32)\ndef load(f):",1).replace("h=z>5e5\n","h=z>5e5; h0=h.copy()\n"),wp.__dict__)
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
    b=min(k for k in KL[p] if k>n); o=wp.between(n,a,b,*KF(p,a),*KF(p,b)); return o,wp.ZN[0]
def project(M,lens,P): q=(np.linalg.inv(M)@np.c_[np.array(P,float),np.ones(len(P))].T).T; z=np.maximum(-q[:,2],.02); k=W*lens/36; return np.c_[q[:,0]/z*k+W/2,-q[:,1]/z*k+H/2]
def r3d(p,n,seed):
    I,Z=raw(p,n); u=n/24
    if p=='A': f=np.exp(-np.clip(Z-9.5,0,200)/9)[...,None]; I=I*f+np.array([.010,.012,.018],np.float32)*(1-f); g=(.35,1.0,1.22)
    if p=='B': f=np.exp(-np.clip(Z-22,0,300)/16)[...,None]; I=I*f+np.array([.008,.011,.018],np.float32)*(1-f); g=(.35,.92,1.16)
    if p=='C': f=np.exp(-np.clip(Z-7,0,300)/12)[...,None]; I=I*f+np.array([.62,.66,.68],np.float32)*(1-f); g=(.10,.95,1.12)
    if p=='K': return sora(I,Z,p,n,seed)
    if p in 'WVUNXYR': return soto(I,Z,p,n,seed)
    if p=='L': return film(I,seed,exp=.48,bloom=.22,con=1.18,sat=1.15,vig=.30).astype(np.float32)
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
@functools.lru_cache(1)
def _ray(): return (np.arange(W,dtype=np.float32)+.5-W/2)[None].repeat(H,0),-((np.arange(H,dtype=np.float32)+.5-H/2)[:,None].repeat(W,1))
def sora(I,Z,p,n,seed):
    '''空と、柱の足もとをかくす霧'''
    M,l=cam(p,n); f=W*l/36; X,Y=_ray(); wz=M[2,3]+Z*(M[2,0]*X/f+M[2,1]*Y/f-M[2,2]); el=(M[2,0]*X/f+M[2,1]*Y/f-M[2,2])/np.sqrt(1+(X**2+Y**2)/f**2); az=np.arctan2(M[1,0]*X/f+M[1,1]*Y/f-M[1,2],M[0,0]*X/f+M[0,1]*Y/f-M[0,2])
    t=np.clip((el+.35)/.95,0,1)[...,None]; sky=(np.array([1.02,.80,.58],np.float32)*(1-t)**2.2+np.array([.20,.31,.46],np.float32)*(1-(1-t)**2.2)); u=n/24; c_=cv2.remap(LK.noise(35,512,1024,1.,1.,0,0,1.75).astype(np.float32),((az+np.pi)*(1024/2.2)+u*9).astype(np.float32)%1023,((el+1)*900).astype(np.float32)%511,cv2.INTER_LINEAR); q=np.clip(c_*.5+.42-np.clip(el-.15,0,1)*.5,0,1)[...,None]; sky=sky*(1-q*.75)+np.array([1.05,.92,.80],np.float32)*q*.75
    a=(Z<900).astype(np.float32)[...,None]; b=1-np.exp(-np.clip(26.-wz,0,60)/6.5)[...,None]; b=b*(.78+.35*np.clip(c_,-1,1)[...,None]).clip(0,1.); d=(1-np.exp(-np.clip(Z-24,0,400)/90))[...,None]; J_=I*np.array([1.12,1.0,.88],np.float32)*1.15; J_=J_*(1-d)+sky*d; J_=J_*(1-b)+sky*b; J_=J_*a+sky*(1-a); return film(J_,seed,exp=.12,bloom=.26,con=1.16,sat=1.08,vig=.30).astype(np.float32)
def yuhi(M,l,h,w,u,I,Z,al,p,k=1.,mist_=1.):
    '''夕日の空と、低いもや。太陽は西の海の上'''
    f=w*l/36; X=(np.arange(w,dtype=np.float32)+.5-w/2)[None].repeat(h,0); Y=-((np.arange(h,dtype=np.float32)+.5-h/2)[:,None].repeat(w,1)); D=np.stack([M[a,0]*X/f+M[a,1]*Y/f-M[a,2] for a in range(3)],-1).astype(np.float32); ln=np.sqrt((D**2).sum(-1)); wz=M[2,3]+Z*D[...,2]; D/=ln[...,None]; s=np.array([-.94,-.16,.115] if p in 'NX' else [-.80,-.50,.14],np.float32); s/=np.linalg.norm(s); mu=np.clip(D@s,-1,1); el=D[...,2]; az=np.arctan2(D[...,1],D[...,0]); t=np.clip(el/.75,0,1)[...,None]; near=np.clip((mu+.2)/1.2,0,1)[...,None]**2
    hz=np.array([.60,.44,.42],np.float32)*(1-near)+np.array([1.28,.70,.34],np.float32)*near; ze=np.array([.115,.17,.30],np.float32); sky=hz*(1-t)**2.1+ze*(1-(1-t)**2.1)
    q=cv2.remap(LK.noise(35,512,1024,1.,1.,0,0,1.75).astype(np.float32),((az+np.pi)*(1024*3/(2*np.pi))+u*5).astype(np.float32)%1024,((np.arctan2(el,.35)+1.6)*560).astype(np.float32)%512,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); q=np.clip(q*.55+.22,0,1)[...,None]*np.clip(el*6,0,1)[...,None]; sky=sky*(1-q*.75)+(np.array([.62,.40,.40],np.float32)*(1-near)+np.array([1.45,.82,.46],np.float32)*near)*q*.75
    sky+=np.exp(-(1-mu)/.0016)[...,None]*np.array([1.3,.85,.45],np.float32)+np.exp(-(1-mu)/.03)[...,None]*np.array([.42,.22,.09],np.float32)+np.clip((mu-.99984)/.00003,0,1)[...,None]*np.array([6.,4.6,2.8],np.float32)
    fc=hz*.80+np.exp(-(1-mu)/.06)[...,None]*np.array([.25,.13,.05],np.float32); low=np.clip(np.exp(-np.clip(wz-1,0,90)/11.),0,1); d=np.clip(Z-10,0,3000); b=1-np.exp(-(d/420+d*low/95)*mist_); b=b[...,None]; a=al[...,None]; J_=I*k; J_=J_*(1-b)+fc*b; return J_*a+sky*(1-a)
def soto(I,Z,p,n,seed):
    al=(Z<2.6e4).astype(np.float32) if p in 'NXYR' else (Z<4500).astype(np.float32); u=n/24; M,l=cam(p,n)
    if p in 'WV': return LK.seafog((I*(1.25 if p=='V' else 1.),al,np.minimum(Z,4500.)*(.30 if p=='W' else .62)),seed,u)
    if p=='U': return LK.dawn((I,al,np.where(al>0,Z*(.36+.4*np.clip((Z-54)/50,0,1)),Z)),seed,u)
    im=yuhi(M,l,H,W,u,I,Z,al,p,1.25,{'N':.8,'Y':.42}.get(p,1.)); return film(im,seed,exp=.12,bloom=.30,con=1.16,sat=1.04,vig=.32).astype(np.float32)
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

# ---- 第2章の図 ----
def circ(cx,cy,r,h=1.,a0=-np.pi/2,w=0.,s=0): t=np.linspace(a0,a0+2*np.pi*h,max(3,int(120*h)+2)); q=r+w*(np.sin(3*t+s)+.6*np.sin(7*t+s*2)+.4*np.sin(13*t+s*3)); return np.c_[cx+q*np.cos(t),cy+q*np.sin(t)]
def fillp(im,p,col,a): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(np.asarray(p)*16)],255,cv2.LINE_AA,4); blend(im,m.astype(np.float32)/255*a,np.array(col,np.float32))
def midl(im,t,sz,x,y,a,col,w=700,sh=False): label(im,t,sz,x-T(t,sz,w).shape[1]/2,y,a,col,w,sh)
def g_hole(p,u,n,s):
    im=paper(); k=88.; cx,cy=480.,325.; h=ss(.15,1.5,u); fillp(im,circ(cx,cy,3*k,1,w=5,s=2),(120,92,66),.20*h); r=np.random.default_rng(5); ha=[[(cx+(3*k+4+4*math.sin(3*a))*math.cos(a),cy+(3*k+4)*math.sin(a)),(cx+(3*k+q)*math.cos(a+.03),cy+(3*k+q)*math.sin(a+.03))] for a,q in zip(np.arange(-1.57,-1.57+6.283*h,.045),r.uniform(12,24,200))]
    ha and blend(im,lines(ha,1.1)*.55,INK); blend(im,lines([circ(cx,cy,3*k,h,w=5,s=2)],3.),INK)
    for i in range(3):
        a=math.radians(90+120*i); x,y=cx+.78*k*math.cos(a),cy-.78*k*math.sin(a); fillp(im,circ(x,y,.675*k),(214,196,166),.9); blend(im,lines([circ(x,y,.675*k*q,1,w=.6,s=i+q*9) for q in(1,)],2.6),INK); blend(im,lines([circ(x,y,.675*k*q,1,w=1.2,s=i+q*9) for q in np.linspace(.12,.9,9)],.9)*.5,INK)
    e=ss(1.35,2.3,u); y=cy+3*k+42; x0,x1=cx-3*k*e,cx+3*k*e; e>0 and blend(im,lines([[(x0,y),(x1,y)],[(x0,y-9),(x0,y+9)],[(x1,y-9),(x1,y+9)]],2.4),RED); big(im,'約6m',92,985,190,1+.12*max(0,1-abs(u-2.05)/.2),ss(1.95,2.1,u),RED,PAP); midl(im,'柱を立てた穴（最大）',24,985,250,ss(2.1,2.4,u),INK)
    c=eo((u-2.9)/.8)
    if c>0:
        X=cx+900*(1-c); L_=4.7*k; B_=1.75*k; q=np.linspace(0,2*np.pi,90); sq=lambda a,b,ex:np.c_[X+a*np.sign(np.cos(q))*np.abs(np.cos(q))**ex,cy+b*np.sign(np.sin(q))*np.abs(np.sin(q))**ex]; body=sq(L_/2,B_/2,.36); fillp(im,body,(250,246,238),.90); f=lambda pts:[(X+a*L_,cy+b*B_) for a,b in pts]; w=[f([(-.20,-.40),(-.11,-.33),(-.11,.33),(-.20,.40),(-.24,.2),(-.24,-.2),(-.20,-.40)]),f([(.27,-.38),(.20,-.32),(.20,.32),(.27,.38),(.30,.2),(.30,-.2),(.27,-.38)]),f([(-.17,-.43),(-.08,-.37),(.18,-.37),(.25,-.43)]),f([(-.17,.43),(-.08,.37),(.18,.37),(.25,.43)]),f([(-.20,-.49),(-.22,-.57),(-.19,-.57),(-.18,-.49)]),f([(-.20,.49),(-.22,.57),(-.19,.57),(-.18,.49)]),f([(-.46,-.30),(-.26,-.36)]),f([(-.46,.30),(-.26,.36)]),f([(.03,-.37),(.03,.37)])]; blend(im,lines([body],3.),RED); blend(im,lines(w,1.8)*.9,RED); a=ss(3.6,3.9,u); midl(im,'乗用車 1台が、すっぽり',34,985,400,a,INK,800); midl(im,'車の長さ 約4.7m',22,985,452,a,INK,600)
    return im
@functools.lru_cache(None)
def rivers():
    """2本の川の道すじと、紙の地図"""
    f=lambda pts:(lambda t:np.c_[np.interp(t,np.arange(len(pts)),[p[0] for p in pts]),np.interp(t,np.arange(len(pts)),[p[1] for p in pts])])(np.linspace(0,len(pts)-1,220)); sm_=lambda q:np.c_[[np.convolve(np.pad(q[:,i],20,mode='edge'),np.hanning(41)/np.hanning(41).sum(),'valid') for i in(0,1)]].T
    return sm_(f([(250,-40),(300,90),(260,200),(360,300),(470,370),(600,452)])),sm_(f([(1010,-40),(950,80),(985,190),(880,300),(760,372),(600,452)])),sm_(f([(600,452),(560,540),(600,630),(560,780)]))
def g_river(p,u,n,s):
    im=paper(); r=np.random.default_rng(3); A_,B_,C_=rivers()
    for k,(x,y,h_) in enumerate(((120,170,70),(200,120,90),(420,110,80),(560,80,110),(700,96,90),(830,120,80),(1100,130,95),(1190,190,70),(640,150,70))): q=[(x-h_*1.1,y+h_*.5),(x-h_*.35,y-h_*.25),(x,y-h_*.5),(x+h_*.4,y-h_*.18),(x+h_*1.1,y+h_*.5)]; blend(im,lines([q],2.)*.55,INK); blend(im,lines([[(x+h_*.05*j,y-h_*.45+j*7),(x+h_*(.18+.09*j),y-h_*.1+j*8)] for j in range(5)],1.1)*.4,INK)
    pts=[]; k1,k2=ss(.1,1.9,u),ss(1.8,2.8,u); m=np.zeros((H,W),np.float32); L_=[]
    for q,k,w in((A_,k1,17),(B_,k1,15),(C_,k2,25)):
        e=int(len(q)*k)
        if e>2: z=np.zeros((H,W),np.uint8); cv2.polylines(z,[np.int32(q[:e]*16)],False,255,w*2,cv2.LINE_AA,4); m=np.maximum(m,z.astype(np.float32)/255); L_+=[q[:e]+np.array([d,3*math.sin(u*3+d)]) for d in(-w*.45,0,w*.45)]
    blend(im,m*(.62+.05*nz(5,40)).clip(.4,.8),np.array([92,136,158],np.float32)); ed=np.clip(cv2.GaussianBlur(m,(0,0),1.6)*(1-cv2.GaussianBlur(m,(0,0),1.6))*4,0,1); blend(im,ed*.7,INK); L_ and blend(im,lines(L_,1.2)*.45*m,WHT)
    for x,y in((578,352),(578,306),(633,352)):
        for i in range(3): a=math.radians(90+120*i); fillp(im,circ(x+7*math.cos(a),y-7*math.sin(a),6.2),(178,52,38),.95)
    a=ss(.3,.7,u); midl(im,'柱の場所',26,602,240,a,RED,800); label(im,'川',40,300,250,ss(.9,1.2,u),INK,800,False); label(im,'川',40,930,250,ss(.9,1.2,u),INK,800,False); label(im,'川の形と位置はイメージ',18,112,672,a,INK,600,False)
    z=1+.10*ss(0,4,u); return cv2.warpAffine(im,np.float32([[z,0,(1-z)*640],[0,z,(1-z)*420]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
@functools.lru_cache(None)
def cedar2d():
    r=np.random.default_rng(7); m=np.zeros((H*2,W*2),np.uint8); X0,Y0,Y1=520*2,650*2,60*2; cv2.fillPoly(m,[np.int32([(X0-22,Y0),(X0+22,Y0),(X0+4,Y1),(X0-4,Y1)])],150,cv2.LINE_AA)
    for i in range(2600):
        t=r.random()**.8; y=Y1+(Y0-150-Y1)*t; w=(26+300*t**.85)*(.72+.28*math.sin(t*62)); x=X0+r.uniform(-1,1)*w; l=r.uniform(14,44); d=1 if x>X0 else -1; cv2.line(m,(int(x),int(y)),(int(x+d*l*.8),int(y+l*.55)),int(r.uniform(70,190)),2,cv2.LINE_AA)
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; ys,xs=np.where(cv2.GaussianBlur(m,(0,0),3)>.22); k=r.choice(len(xs),620); return m,np.c_[xs[k],ys[k]].astype(float),r.uniform(.3,3.0,620),np.c_[r.uniform(-200,1500,620),r.uniform(-120,420,620)],np.sort(r.exponential(1.,620))[r.permutation(620)],r.uniform(0,6.3,620)
def dots(im,P,a,rad,col=(150,226,255)):
    m=np.zeros((H,W),np.uint8)
    for (x,y),b in zip(P,a):
        if b>.02: cv2.circle(m,(int(x*16),int(y*16)),int(rad*16*(.6+.4*b)),int(255*min(1,b)),-1,cv2.LINE_AA,4)
    m=m.astype(np.float32)/255; g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H)); im+=(m*.95+g*1.9)[...,None]*np.array(col,np.float32)*.9
def g_carbon(p,u,n,s):
    m,P,ta,Q,fd,ph=cedar2d(); im=np.zeros((H,W,3),np.float32)+np.array([9,13,19],np.float32); im+=np.exp(-(((xx-520)/520)**2+((yy-330)/360)**2))[...,None]*np.array([16,28,38],np.float32); dead=ss(3.5,4.5,u); c=np.array([58,104,74],np.float32)*(1-dead)+np.array([88,76,64],np.float32)*dead; im+=m[...,None]*c*(.9-.25*dead); im[650:]*=.6
    e=np.clip((u-ta+1.1)/1.1,0,1); e=e*e*(3-2*e); a=np.clip((u-ta+1.2)/.3,0,1)*(.7+.3*np.sin(u*3+ph)); cv=np.sin(e*np.pi)[:,None]*np.c_[40*np.sin(ph),40*np.cos(ph)]; R_=Q+(P-Q)*e[:,None]+cv; gone=np.clip((u-4.1)/2.3,0,1)*.95; k=np.clip((fd/ (gone+1e-6)-1)*6,0,1); a*=k*np.where((ta>3.0)&(u>3.4),0,1); R_[:,1]-=(1-k)*26; dots(im,R_,a,2.3)
    big(im,'炭素14',96,1000,190,1.,ss(1.4,1.7,u),np.array([232,244,250],np.float32),BLK); midl(im,'空気の中の炭素の、ごく一部',24,1000,254,ss(1.6,1.9,u),WHT,600); midl(im,'枯れると、入ってこない',31,985,400,ss(3.6,3.9,u),WHT,700); midl(im,'決まった速さで、減っていく',31,985,456,ss(4.6,4.9,u),np.array([255,176,140],np.float32),700); return im
def g_clock(p,u,n,s):
    im=np.zeros((H,W,3),np.float32)+np.array([9,13,19],np.float32); im+=np.exp(-(((xx-640)/700)**2+((yy-360)/380)**2))[...,None]*np.array([12,20,27],np.float32); x0,y0,dx,dy=210.,560.,68.,19.; P=[];a=[]; N0=22; f=lambda t:N0*.5**(t/5730.)
    for i in range(13):
        for j in range(N0):
            on=np.clip((f(i*500)-j),0,1); b=ss(.05+i*.07,.35+i*.07,u); P.append((x0+i*dx,y0-14-j*dy)); a.append(b*(on if on>.3 else 0)*.9)
    dots(im,P,a,4.); q=np.arange(0,6001,100); C=np.c_[x0+q/500*dx,y0-14-(f(q)-.5)*dy]; k=ss(.5,1.5,u); e=int(len(C)*k); e>2 and blend(im,lines([C[:e]],2.6)*.9,np.array([255,190,150],np.float32)); blend(im,lines([[(x0-34,y0),(x0+12.6*dx,y0)],[(x0-34,y0),(x0-34,y0-N0*dy-24)]],2.)*.9,WHT)
    for i in range(0,13,2): midl(im,f'{i*500}',18,x0+i*dx,y0+8,.9*ss(.2,.6,u),WHT,600)
    midl(im,'枯れてからの年数（年）',22,x0+6*dx,y0+42,ss(.3,.7,u),WHT,600); label(im,'残った炭素14',22,x0-60,y0-N0*dy-66,ss(.3,.7,u),WHT,600)
    t=752.; g1,g2=ss(1.5,2.1,u),ss(2.1,2.7,u); X,Y=x0+t/500*dx,y0-14-(f(t)-.5)*dy; r_=np.array([255,98,70],np.float32); g1>0 and blend(im,lines([[(x0-34,Y),(x0-34+(X-x0+34)*g1,Y)]],3.4),r_); g2>0 and blend(im,lines([[(X,Y),(X,Y+(y0-Y)*g2)],[(X-9,y0-15),(X,y0),(X+9,y0-15)] if g2>.98 else [(X,Y),(X,Y+1)]],3.4),r_)
    midl(im,'量を測ると、年数が分かる',30,960,176,ss(2.2,2.6,u),np.array([255,196,170],np.float32),800); midl(im,'約5,730年で、半分になる',20,960,222,ss(2.5,2.9,u),WHT,600); big(im,'木の中の時計',80,960,112,1.,ss(3.1,3.3,u),np.array([240,246,250],np.float32),BLK); return im
@functools.lru_cache(None)
def fillsrc():
    I=max(k for k in range(1424,1616) if os.path.exists(f'/root/iz2/k/{k:04d}.exr')); a=film(LK.load(f'/root/iz2/k/{I:04d}.exr')[0],3,exp=.42,bloom=.2,con=1.16,sat=.95,vig=.36,grain=0.).astype(np.float32); b=film(LK.load('/root/iz7/k/Q0000.exr')[0],3,exp=.48,bloom=.2,con=1.16,sat=1.05,vig=.32,grain=0.).astype(np.float32); m=np.clip((b[...,0]-b[...,1]*1.75)/18,0,1); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),1.2); l=b@np.array([.3,.6,.1],np.float32); g=b*(1-m[...,None])+(l*1.12+16)[...,None]*np.array([1.06,.95,.80],np.float32)*m[...,None]
    s=np.array([92,72,54],np.float32)*(1+.16*nz(41,60)+.10*nz(42,14)+.12*nz(43,4))[...,None]; return a,s,g,b,m
def g_fill(p,u,n,s):
    a,so_,g,b,m=fillsrc(); q=nz(44,120)*.22; w1=np.clip((ss(.3,1.35,u)*2.2-.6+q-.45*np.hypot((xx-W/2)/W,(yy-H/2)/H))/.18,0,1)[...,None]; im=a*(1-w1)+so_*w1; c=np.floor(xx/64)*.013+np.floor(yy/27)*.021; h=(np.sin(np.floor(yy/27)*12.9+np.floor(xx/64)*78.2)*43758.5)%1; w2=np.clip((ss(1.25,2.7,u)*1.5-.25-yy/H*.9-.12*h)/.03,0,1)[...,None]; im=im*(1-w2)+g*w2
    for i,(x,y) in enumerate(((3.2-3.2,6.1),(0,0),(7.3,0))):
        k=ss(3.0+.28*i,3.35+.28*i,u)
        if k<=0: continue
        f=W*30/36/22.2; X,Y=W/2+(x-3.2)*f,H/2-(y-3.05)*f; d=np.clip((78*k*1.15-np.hypot(xx-X,yy-Y))/6,0,1)*np.clip(m*1.2,0,1); im=im*(1-d[...,None])+b*d[...,None]; gl=np.exp(-((np.hypot(xx-X,yy-Y)-84*k)/9)**2)*(1-k)*1.2; im+=gl[...,None]*np.array([190,70,44],np.float32)
    z=1.02+.05*u/6; im=cv2.warpAffine(im,np.float32([[z,0,(1-z)*600],[0,z,(1-z)*400]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); a_=ss(4.2,4.5,u); a_>0 and big(im,'赤い丸 ＝ 柱の場所',76,640,650,1.,a_,np.array([255,252,244],np.float32),BLK); return im
def xray(im,l,m):
    """拝殿の下に、点線で柱の跡を重ねる(2-2)"""
    u=m/24; s=l['sh'][0]; f=s['a']+(s['b']-s['a'])*m/(l['n']-1); M,ln=cam('D',int(round(f))); a=ss(2.6,3.2,u)
    if a<=0: return
    pu=.75+.25*math.sin(u*4.2); ps=[]
    for i,(x,y) in enumerate([(x,y) for y in(-58.,-64.5,-71.) for x in(-5.,0.,5.)]):
        k=ss(2.6+.12*i,3.0+.12*i,u); t=np.linspace(0,6.283,25)
        for j in range(12): q=np.linspace(t[2*j],t[2*j+1],5); k>j/12 and ps.append(project(M,ln,np.c_[x+1.15*np.cos(q),y+1.15*np.sin(q),0*q+.05]))
    if ps: g=lines(ps,3.2); shad(im,g,.4*a); blend(im,cv2.GaussianBlur(g,(0,0),6)*.9*pu*a,np.array([255,150,110],np.float32)); blend(im,g*a,np.array([255,236,222],np.float32))
CP={'2-1':('1999年9月　発掘調査が始まる','公開資料と写真をもとにした再現CG'),'2-2':('1957〜58年　拝殿の工事','柱の跡の数と位置はイメージ'),'2-3':('4世紀ごろの土器と勾玉','再現CG'),'2-12':('詰め石','復元イメージ'),'2-13':('鉄の釘と、鉄の帯','再現CG'),'2-17':('柱の年輪','再現CG')}

# ---- 第3章で足した図 ----
def g_aged(p,u,n,s):
    k=ss(-.4,4.6,u); im=paperview(view(640+300*k,560+260*k,1.75-.35*k,.05-.03*k,(W/2,H/2-30))); im*=1-.42*ss(.9,1.4,u)*np.clip((yy-380)/190,0,1)[...,None]
    c=np.array([250,238,212],np.float32); g=ss(1.3,2.2,u); X=lambda y:180+(y-1100)*920/600.; Y=606
    if g>0:
        ps=[[(180,Y),(180+920*g,Y)]]+[[(X(y),Y-(13 if y%100==0 else 6)),(X(y),Y)] for y in range(1100,1701,20) if X(y)<=180+920*g]; blend(im,lines(ps,2.)*.95,c); [midl(im,str(y),20,X(y),Y+12,ss(0,.2,g-(y-1100)/600+.2),c,600) for y in range(1100,1701,100)]
        q=ss(2.0,2.8,u); m=np.zeros((H,W),np.float32); m[Y-9:Y+4,int(X(1200)):int(X(1200)+(X(1600)-X(1200))*q)]=1; blend(im,m*.85,np.array([232,84,58],np.float32)); label(im,'描かれた時代の見立て（写された年代には諸説あり）',19,180,652,ss(2.4,2.7,u),c,600)
    return im
def hito(x,y,h):
    """正面を向いた人の形。身長h(px)、足もと(x,y)"""
    k=h/170.; P=lambda *q:[(x+a*k,y-b*k) for a,b in q]; L_=[(-6,83),(-22,100),(-27,88),(-25,132),(-21,143),(-8,147),(-6,152)]; body=P((-3,78),(-5,2),(-16,0),(-15,5),(-17,80),(-18,108),(-22,86),(-27,84),(-28,92),(-25,134),(-20,143),(-7,147),(-6,153),(6,153),(7,147),(20,143),(25,134),(28,92),(27,84),(22,86),(18,108),(17,80),(15,5),(16,0),(5,2),(3,78)); return body,P(*[(11*math.cos(a),160+13*math.sin(a)) for a in np.linspace(0,6.283,24)])
def g_jo(p,u,n,s):
    k=ss(0,1.0,u); cx,cy=GX[1],GY[1]; z=.80+1.62*k+.05*p; M=view(cx,cy,z,.02*(1-k),(W/2-290*k,H/2+6*k)); w_=ss(.35,1.0,u)
    def mk(P): pap=sheet()[0]; Y,X=np.ogrid[0:CH,0:CW]; m=(np.clip((np.hypot(X-cx,Y-cy)-BR-6)/8,0,1)*w_).astype(np.float32)[...,None]; P[:]=P*(1-m)+pap*m
    im=paperview(M,marks=mk); R=BR*z; X0,Y0=tp(M,np.array([[cx,cy]],float))[0]; w=ss(1.0,1.6,u); c=RED
    if w>0: y=Y0; blend(im,lines([[(X0-R*w,y),(X0+R*w,y)],[(X0-R*w,y-14),(X0-R*w,y+14)],[(X0+R*w,y-14),(X0+R*w,y+14)]],4.4),c)
    big(im,'一丈',150,1010,190,1+.14*max(0,1-abs(u-1.35)/.18),ss(1.2,1.35,u),INK,np.array([226,206,168],np.float32)); a=ss(1.75,2.0,u); midl(im,'＝ 直径 約3m',46,1010,276,a,INK,800,False)
    h=eo((u-2.1)/.5)
    if h>0:
        H_=R*2*1.7/3.03; b,q=hito(X0+R+80,Y0+R,H_); fillp(im,b,(40,33,30),.95*h); fillp(im,q,(40,33,30),.95*h); midl(im,'身長 1.7m',20,X0+R+80,Y0+R+10,h,INK,700,False)
    e=ss(2.85,3.2,u); im*=1-.30*ss(4.2,4.6,u)*np.clip((xx-700)/200,0,1)[...,None]*0; big(im,'あまりに、大きい',58,1010,430,1.,e*(1-ss(4.15,4.3,u)),INK,np.array([226,206,168],np.float32)); big(im,'信じて、いいのか？',50,1015,430,1+.10*max(0,1-abs(u-4.45)/.18),ss(4.3,4.45,u),RED,np.array([226,206,168],np.float32)); return im
def g_same(p,u,n,s):
    """図の一丈と、発掘の3mを、同じ線にのせる"""
    im=paper(); R=176.; cy=318.; ax,bx=342.,938.; k1,k2=eo(u/.5),eo((u-1.25)/.55)
    def disc(src,M,cx,a):
        o=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA if M[0,0]<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); m=np.clip(R+15-np.hypot(xx-cx,yy-cy),0,1)*a; sh=np.exp(-np.clip(np.hypot(xx-cx-6,yy-cy-12)-R-8,0,99)/14)*.28*a; im[:]=im*(1-sh[...,None]); im[:]=im*(1-m[...,None])+o*m[...,None]
    if k1>0: z=R/BR; x_=ax-500*(1-k1); pv=paperview(view(GX[1],GY[1],z,0,(x_,cy))); disc(pv,np.float32([[1,0,0],[0,1,0]]),x_,1)
    if k2>0: r_=abs(project(PM,PL,[(1.5,0,-1.3)])[0][0]-project(PM,PL,[(0,0,-1.3)])[0][0]); z=R/r_; x_=bx+500*(1-k2); disc(pitstill()*1.12,np.float32([[z,0,x_-z*PC[0]],[0,z,cy-z*PC[1]]]),x_,1)
    midl(im,'図の柱',30,ax,64,k1,INK,800,False); midl(im,'掘り出された柱',30,bx,64,k2,INK,800,False)
    g=ss(1.9,2.6,u); g>0 and blend(im,lines([[(ax-R-40,cy+q),(ax-R-40+(bx-ax+2*R+80)*g,cy+q)] for q in(-R,R)],2.6)*.95,RED); a=ss(2.4,2.7,u); a>0 and blend(im,lines([[(640,cy-R+6),(640,cy+R-6)],[(632,cy-R+20),(640,cy-R+5),(648,cy-R+20)],[(632,cy+R-20),(640,cy+R-5),(648,cy+R-20)]],2.6)*a,RED); fillr=np.zeros((H,W),np.float32)
    big(im,'約3m',58,640,cy,1.,a,RED,PAP); midl(im,'一丈（約3m）',32,ax,cy+R+26,ss(.9,1.2,u),INK,800,False); midl(im,'約3m（発掘で確認）',32,bx,cy+R+26,ss(1.9,2.2,u),INK,800,False); big(im,'大げさでは、なかった',82,640,632,1+.12*max(0,1-abs(u-3.55)/.18),ss(3.4,3.55,u),RED,PAP); return im
def g_tate(p,u,n,s):
    """24mの木を起こして、いまの本殿とくらべる"""
    im=paper(); k=20.5; G_=600.; x0=430.; P=lambda x,h:(x0+x*k,G_-h*k); ps=[[P(-8,0),P(-8,1),P(8,1),P(8,0)],[P(-7.4,5),P(7.4,5)],[P(-7.4,5.6),P(7.4,5.6)],[P(-7.4,5),P(-7.4,6.4),P(7.4,6.4),P(7.4,5)],[P(-5.6,5.6),P(-5.6,10.8),P(5.6,10.8),P(5.6,5.6)],[P(0,19.),P(-3.2,14.6),P(-6.4,12.),P(-9.3,10.9),P(-9.,10.),P(9.,10.),P(9.3,10.9),P(6.4,12.),P(3.2,14.6),P(0,19.)],[P(.6,18.4),P(-3.4,24)],[P(-.6,18.4),P(3.4,24)]]+[[P(x,1),P(x,5)] for x in(-5.6,-2.8,0,2.8,5.6)]+[[P(x,5.6),P(x,10.)] for x in(-2.8,0,2.8)]+[[P(q*3.2*0+q*x,10.9+(19-10.9)*(1-abs(x)/9.3)**1.35*.96),P(q*x,10.2)] for q in(-1,1) for x in np.arange(.6,8.8,.55)]
    fillp(im,ps[5],(196,186,170),.55); blend(im,lines(ps,2.2)*.95,INK); blend(im,lines([[(60,G_),(1220,G_)]],2.4),INK); midl(im,'いまの本殿',28,x0,G_+14,1,INK,800,False)
    a=eo((u-.15)/1.25)*math.pi/2; bx,by=770.,G_-2; L_=24*k; w=1.3*k; d=np.array([math.cos(a),-math.sin(a)]); q=np.array([math.sin(a),math.cos(a)]); o=np.array([bx,by])-q*0; c=[o,o+d*L_,o+d*L_-q*w,o-q*w]; fillp(im,c,(176,128,84),.95); g=[[c[0]+(c[3]-c[0])*t+d*L_*e0,c[0]+(c[3]-c[0])*t+d*L_*e1] for t,e0,e1 in((.2,.03,.5),(.35,.3,.9),(.55,.05,.7),(.72,.4,.97),(.85,.1,.45))]; blend(im,lines(g,1.2)*.5,INK); blend(im,lines([c+[c[0]]],2.6),INK)
    e=ss(1.2,1.6,u); y=G_-24*k; e>0 and blend(im,lines([[(x0-90,y),(x0-90+(bx+60-x0+90)*e,y)]],2.4),RED); big(im,'約24m',96,1000,250,1+.12*max(0,1-abs(u-1.5)/.15),ss(1.35,1.5,u),RED,PAP); midl(im,'横の木 1本の長さ',26,1000,318,ss(1.5,1.7,u),INK,700,False); return im
def g_search(p,u,n,s):
    t=[0,.9,1.55,2.2,2.85,3.6]; X=np.interp(u,t,[750,420,1080,760,900,750]); 
    f=lambda v:(lambda i,q:v[i]+(v[i+1]-v[i])*q*q*(3-2*q))(*(lambda i:(i,(u-t[i])/(t[i+1]-t[i])))(min(4,max(0,int(np.searchsorted(t,u,'right')-1))))); im=paperview(view(f([750,430,1070,1080,760,750]),f([660,340,420,980,1500,1000]),f([.86,1.25,1.3,1.3,1.15,.62]),0,(W/2,H/2))); d=np.hypot(xx-W/2,yy-H/2); k=ss(.7,1.2,u); im*=(1-k*(1-(.34+.72*np.exp(-(d/250)**4))))[...,None]; return im
def suji(im,p,f,P,Q,a,col,w=3.,e=(0,0,.4)):
    """3Dの場面に寸法の線をおく"""
    M,l=cam(p,f); P,Q,e=np.array(P,float),np.array(Q,float),np.array(e,float); q=project(M,l,[P,P+(Q-P)*a,P-e,P+e,P+(Q-P)*a-e,P+(Q-P)*a+e]); g=lines([q[:2],q[2:4],q[4:6]],w); shad(im,g,.5); blend(im,g,np.array(col,np.float32)); return (q[0]+q[1])/2
CP={'3-3':('',''),'3-7':('謎3の答え　神殿の設計図とみられる','金輪御造営差図は、本作の描き起こし'),'3-9':('桁（けた）　長さ八丈','復元イメージ'),'3-11':('9本の柱','復元イメージ')}; CP.pop('3-3')

# ---- 第4章の図 ----
def miyako(I,Z,p,n,seed):
    """都の建物。朝の光と、うすいもや"""
    M,l=cam(p,n); f=W*l/36; X,Y=_ray(); el=(M[2,0]*X/f+M[2,1]*Y/f-M[2,2])/np.sqrt(1+(X**2+Y**2)/f**2); az=np.arctan2(M[1,0]*X/f+M[1,1]*Y/f-M[1,2],M[0,0]*X/f+M[0,1]*Y/f-M[0,2]); t=np.clip(el/.62,0,1)[...,None]; u=n/24
    sky=np.array([1.10,.84,.58],np.float32)*(1-t)**1.8+np.array([.26,.37,.50],np.float32)*(1-(1-t)**1.8); q=cv2.remap(LK.noise(35,512,1024,1.,1.,0,0,1.75).astype(np.float32),((az+np.pi)*(1024/2.4)+u*7).astype(np.float32)%1023,((el+1)*1100).astype(np.float32)%511,cv2.INTER_LINEAR); q=np.clip(q*.5+.32,0,1)[...,None]*np.clip(el*9,0,1)[...,None]; sky=sky*(1-q*.7)+np.array([1.12,.95,.80],np.float32)*q*.7
    a=(Z<2500).astype(np.float32)[...,None]; d=(1-np.exp(-np.clip(Z-(60 if p=='O' else 36),0,900)/(170 if p=='O' else 110)))[...,None]; hz=np.array([1.00,.80,.60],np.float32); J_=I*np.array([1.22,1.0,.80],np.float32)*1.1; J_=J_*(1-d)+hz*d; J_=J_*a+sky*(1-a); return film(J_,seed,exp=.10,bloom=.26,con=1.18,sat=1.05,vig=.32).astype(np.float32)
@functools.lru_cache(None)
def elev(k):
    """正面図を、線と、うすい陰にする。1m=8.9px(1280幅)。返り: 濃さ、地面のy、中心のx、px/m"""
    I,al,Z=LK.load(f'/root/iz9/k/{k}0000.exr'); pm=W*253/36/900.; g=int(H/2+23*pm); o=((Z>780)&(Z<942)).astype(np.float32); o[g+1:]=0; L_=np.clip(I@np.array([.3,.55,.15],np.float32),0,1.2)**.45; e=np.hypot(cv2.Sobel(L_,5,1,0,ksize=3),cv2.Sobel(L_,5,0,1,ksize=3)); ed=np.clip(e*1.0-.10,0,1); q=np.clip(np.hypot(cv2.Sobel(o,5,1,0),cv2.Sobel(o,5,0,1)),0,1); m=np.clip(np.maximum(ed*.85,q)+o*np.clip(1.02-L_,0,1)*.62,0,1)*np.maximum(o,q); return m.astype(np.float32),g,W/2,pm
def oku(im,k,x,Y,px,a=1.,top=1e9,col=INK,flip=1):
    """k:'E'大仏殿 'F'大極殿 'T'出雲の神殿 'H'いまの本殿。中心x、地面Y、1mのpx"""
    if a<=0: return
    if k=='H':
        P=lambda q,h:(x+q*px,Y-h*px); ps=[[P(-8,0),P(-8,1),P(8,1),P(8,0)],[P(-7.4,5),P(7.4,5)],[P(-7.4,5.6),P(7.4,5.6)],[P(-7.4,5),P(-7.4,6.4),P(7.4,6.4),P(7.4,5)],[P(-5.6,5.6),P(-5.6,10.8),P(5.6,10.8),P(5.6,5.6)],[P(0,19.),P(-3.2,14.6),P(-6.4,12.),P(-9.3,10.9),P(-9.,10.),P(9.,10.),P(9.3,10.9),P(6.4,12.),P(3.2,14.6),P(0,19.)],[P(.6,18.4),P(-3.4,24)],[P(-.6,18.4),P(3.4,24)]]+[[P(q,1),P(q,5)] for q in(-5.6,-2.8,0,2.8,5.6)]; fillp(im,ps[5],(150,142,130),.5*a); blend(im,lines(ps,1.8)*.95*a,col); return
    if k=='T': m,t0=tmask(); sc=px*48/(610-t0); M=np.float32([[sc,0,x-680*sc],[0,sc,Y-610*sc]]); m=m*1.35
    else: m,g,cx,pm=elev(k); sc=px/pm; M=np.float32([[sc,0,x-cx*sc],[0,sc,Y-g*sc]])
    q=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),max(.3,.42/sc)) if sc<.8 else m,M,(W,H),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC).clip(0,1); q*=np.clip((yy-(Y-top))/6,0,1); blend(im,q*a,col)
def wbar(im,x0,x1,y,a,col=RED,w=2.4): a>0 and blend(im,lines([[(x0,y),(x0+(x1-x0)*a,y)]],w)*.95,np.array(col,np.float32))
def g_jou(p,u,n,s):
    """32丈、16丈、8丈。 a=0:名前 10:メートル 20:疑いと味方"""
    st=int(s['a']); im=paper(); Y=628.; px=5.45; X_=(330.,800.,1115.); hs=(96.,48.,24.); t0=(1.9,3.56,5.05) if st==0 else (-9,)*3; fade=ss(4.2,5.0,u) if st==20 else 0; bl=ss(1.2,2.6,u)*0
    for i,(x,h) in enumerate(zip(X_,hs)):
        g=eo((u-t0[i])/.9); a=1-fade*(.90 if i!=1 else 0)
        if g<=0: continue
        k,q=('H',px) if i==2 else ('T',px*h/48.); oku(im,k,x-(60 if i==0 else 34 if i==1 else 0),Y,q,.95*a,h*px*1.04*g)
        y=Y-h*px; x0=x-(210 if i==0 else 150 if i==1 else 88); wbar(im,x0,x0+(120 if i==0 else 96 if i==1 else 150),y,ss(t0[i]+.4,t0[i]+.8,u)*(a>.2)); lab=('32丈','16丈','8丈')[i]; tm=(1.79,2.77,3.8)[i]; m_=st>0 and (st==20 or u>tm); s_=('96m','48m','24m')[i] if m_ else lab; pop=1+.22*max(0,1-abs(u-tm)/.16) if st==10 else 1; big(im,s_,(62,54,44)[i],x0+(60 if i==0 else 48 if i==1 else 75),y-40,pop,ss(t0[i]+.3,t0[i]+.6,u)*a,RED,PAP); midl(im,('大昔','その後','いま')[i],26,x-(40 if i==0 else 20 if i==1 else 0),Y+16,ss(t0[i],t0[i]+.3,u)*a,INK,700)
    blend(im,lines([[(0,Y),(W,Y)]],2.)*.9,INK); label(im,'出雲大社に残る言い伝え' if st==0 else '1丈を約3mとした本作の計算',19,40,682,1,INK,600)
    if st==10:
        a=ss(.2,.5,u)*(1-ss(4.6,4.9,u)); midl(im,'1丈 ＝ 約3m',44,860,90,a,INK,800)
        for i,(x0,y0,x1,y1) in enumerate(((430,130,640,330),(880,372,1010,466))):
            e=ss(4.8+.55*i,5.3+.55*i,u); t=np.linspace(0,1,40)[:max(2,int(40*e))]; q=np.c_[x0+(x1-x0)*t,y0+(y1-y0)*t-60*np.sin(np.pi*t)*(1-.4*t)]
            if e>0: blend(im,lines([q]+([[(x1-22,y1-16),(x1,y1),(x1+2,y1-27)]] if e>.97 else []),3.6)*.95,INK); big(im,'半分',44,(x0+x1)/2+66,(y0+y1)/2-76,1.,ss(5.0+.55*i,5.3+.55*i,u),INK,PAP)
    if st==20:
        a=ss(1.95,2.2,u)*(1-ss(4.1,4.4,u)); [big(im,'半分',44,x,y,1.,1-ss(1.7,2.,u),INK,PAP) for x,y in((601,154),(1011,343))]; big(im,'きれいすぎる？',84,850,170,1.,a,RED,PAP); e=ss(4.6,5.2,u)
        if e>0: t=np.linspace(-1.6,-1.6+6.4*e,120); blend(im,lines([np.c_[770+150*np.cos(t),480+190*np.sin(t)]],5.)*.9,RED)
    return im
def g_san(p,u,n,s):
    im=paper()
    for i,(w_,x,t0) in enumerate((('雲太',990,.05),('和二',640,.78),('京三',290,1.36))):
        for j,ch in enumerate(w_): big(im,ch,230,x,215+j*275,1+.30*max(0,1-abs(u-t0-.12*j)/.16),ss(t0+.12*j-.05,t0+.12*j+.05,u),INK if j==0 else RED,PAP)
    label(im,'うんた',26,1110,330,ss(.1,.3,u),INK,700); label(im,'わに',26,760,330,ss(.8,1.,u),INK,700); label(im,'きょうさん',26,410,330,ss(1.4,1.6,u),INK,700); return im
CO=[[(137.9,34.6),(137.0,34.6),(137.25,34.78),(136.95,34.8),(136.78,35.02),(136.55,34.65),(136.9,34.28),(136.35,34.15),(136.02,33.75),(135.77,33.44),(135.4,33.65),(135.1,33.92),(135.1,34.22),(135.2,34.35),(135.43,34.62),(135.2,34.69),(135.0,34.64),(134.65,34.77),(134.3,34.7),(133.95,34.56),(133.75,34.45),(133.4,34.45),(133.15,34.36),(132.9,34.28),(132.55,34.2),(132.42,34.36),(132.2,34.1),(132.1,33.9),(131.55,34.02),(131.2,33.92),(130.93,33.95),(130.88,34.3),(131.4,34.42),(131.7,34.67),(132.05,34.92),(132.4,35.16),(132.62,35.38),(132.68,35.46),(133.05,35.57),(133.32,35.58),(133.2,35.47),(133.42,35.46),(133.7,35.53),(134.2,35.55),(134.65,35.67),(135.0,35.68),(135.24,35.78),(135.3,35.56),(135.75,35.5),(136.05,35.66),(135.97,35.95),(136.12,36.22),(136.4,36.42),(136.7,36.8),(136.7,37.6),(138.6,37.6),(138.6,34.6)],[(132.02,33.35),(132.5,33.55),(132.7,33.88),(132.97,34.11),(133.3,33.97),(133.6,34.12),(133.65,34.25),(134.0,34.38),(134.35,34.32),(134.62,34.22),(134.6,34.0),(134.75,33.83),(134.4,33.6),(134.18,33.25),(133.92,33.5),(133.5,33.5),(133.25,33.3),(133.,32.7),(132.6,32.9),(132.4,33.22)],[(135.01,34.6),(134.92,34.35),(134.8,34.2),(134.68,34.27),(134.84,34.5)],[(130.93,33.9),(131.05,33.65),(131.7,33.66),(131.68,33.35),(131.92,33.25),(131.95,32.3),(129.,32.3),(129.,33.8)]]
MP=lambda o,a:(640+(o-134.95)*196,372-(a-34.95)*238)
@functools.lru_cache(None)
def chizu():
    im=paper(); sea=np.ones((H,W),np.float32); ps=[]
    for c_ in CO+[[(136.12+.10*math.cos(t)+.06*math.sin(t),35.27-.22*math.sin(t)) for t in np.linspace(0,6.283,14)[:-1]]]:
        q=np.array([MP(*p) for p in c_]); r_=np.random.default_rng(len(c_)); 
        for _ in range(3): d=np.roll(q,-1,0); m_=(q+d)/2+r_.normal(0,1,(len(q),2))*.07*np.hypot(*(d-q).T)[:,None].clip(0,40); q=np.stack([q,m_],1).reshape(-1,2)
        q=(q+np.roll(q,1,0)+np.roll(q,-1,0))/3; ps.append(np.r_[q,q[:1]]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(q*16)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255; sea=sea*(1-m) if len(ps)<5 else np.maximum(sea,m)
    im=im*(1-(sea*.42)[...,None])+np.array([128,158,170],np.float32)*(sea*.42)[...,None]; g=np.clip(cv2.GaussianBlur(sea,(0,0),9)-.02,0,1)*(1-sea); blend(im,g*.30,np.array([128,104,72],np.float32)); im*=(1+.035*nz(51,26)+.03*nz(52,5))[...,None]; blend(im,lines(ps,2.2)*.85,INK); return im
def g_chizu(p,u,n,s):
    im=chizu().copy(); z=1.05
    P=((132.69,35.40,'雲','出雲','出雲太郎',.0,4.42,(-10,-110)),(135.84,34.69,'和','大和（奈良）','大和二郎',1.3,5.07,(40,60)),(135.75,35.01,'京','京の都（京都）','京三郎',2.6,5.79,(60,-120)))
    for o,a,ch,nm,tr,t0,t1,(dx,dy) in P:
        x,y=MP(o,a); k=eo((u-t0)/.55)
        if k<=0: continue
        e=ss(t0+.4,t0+.6,u); r_=9+26*max(0,1-abs(u-t0-.5)/.3); fillp(im,circ(x,y,9),(190,44,30),e); blend(im,lines([circ(x,y,r_+6)],2.4)*e*.8,RED); X,Y=x+dx,y+dy; blend(im,lines([[(x,y),(X+(-20 if dx<0 else -10),Y+(46 if dy<0 else -44))]],2.)*e*.8,RED); big(im,ch,120,640+(X-640)*k,-80+(Y+80)*k,1.6-.6*k,1,INK,PAP); label(im,nm,28,X+68,Y-34,ss(t0+.45,t0+.7,u),INK,800); a_=ss(t1-.05,t1+.1,u); a_>0 and label(im,tr,40,X+68,Y+2,a_,RED,800)
    midl(im,'大きな順に、ならべた歌',62,470,612,ss(6.6,6.9,u),INK,800); label(im,'略図',17,40,40,1,INK,600); return im
def g_kura(p,u,n,s):
    im=paper(); Y=600.; px=8.2; oku(im,'E',400,Y,px,.95*ss(0,.5,u)); blend(im,lines([[(0,Y),(W,Y)]],2.)*.9,INK); g=eo((u-4.2)/1.0); oku(im,'T',960,Y,px,.95,48*px*1.04*g if g>0 else 0) if g>0 else None
    a=ss(1.4,1.9,u); y=Y-45*px; wbar(im,60,1230,y,ss(1.4,2.6,u),INK,2.6); big(im,'約45m',62,170,y+44,1+.14*max(0,1-abs(u-1.9)/.16),a,INK,PAP); midl(im,'奈良の大仏殿',28,400,Y+16,1,INK,800); midl(im,'出雲の神殿（言い伝え）',28,960,Y+16,ss(4.3,4.6,u),INK,800)
    q=ss(3.0,3.4,u)*(1-ss(4.3,4.6,u)); q>0 and big(im,'これより上？',52,960,y-52,1.,q,RED,PAP); y2=Y-48*px; wbar(im,700,1230,y2,ss(4.9,5.5,u),RED,4.); big(im,'48m',96,1140,y2-58,1+.14*max(0,1-abs(u-5.2)/.16),ss(5.05,5.2,u),RED,PAP); big(im,'ぴたりと、合う',72,560,96,1+.14*max(0,1-abs(u-6.5)/.16),ss(6.35,6.5,u),RED,PAP); label(im,'大仏殿の高さは、当時の推定',17,40,40,1,INK,600); return im
def g_ochi(p,u,n,s):
    im=g_kura(1,7.6,n,s); k=ss(1.75,3.6,u); a=26*k; mx=xx+a*np.sin(yy/46+u*3.1)*np.sin(xx/170+u*1.3)+a*.5*np.sin(yy/19-u*4.3); my=yy+a*.8*np.sin(xx/61-u*2.6)+a*.4*np.sin((xx+yy)/27+u*5); im=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); d=ss(2.0,2.75,u); return im*(1-d*(1-.16*np.exp(-(np.hypot(xx-640,yy-380)/420)**2)))[...,None]
def yuka(cx,cy,w,d): return [(cx-w/2+d*.35,cy-d*.42),(cx+w/2+d*.35,cy-d*.42),(cx+w/2-d*.35,cy+d*.42),(cx-w/2-d*.35,cy+d*.42)]
def g_hiro(p,u,n,s):
    im=paper(); Y=470.; px=6.6; q=ss(1.9,2.7,u); x=590.; k=ss(2.5,3.4,u)
    if k>0: P=np.array(yuka(x,Y+40,86*px,50*px*.62)); c_=P.mean(0); P=c_+(P-c_)*k; fillp(im,P,(206,74,50),.62); blend(im,lines([np.r_[P,P[:1]]],3.)*.9,RED); hs=[[P[0]+(P[3]-P[0])*t,P[1]+(P[2]-P[1])*t] for t in np.linspace(.1,.9,8)]; blend(im,lines(hs,1.2)*.5,RED)
    oku(im,'E',x,Y,px,.95*(1-.62*k)); blend(im,lines([[(0,Y),(W,Y)]],1.6)*.7*(1-k),INK); th=math.pi/2*(1-q); bx,by=x-46*px-44,Y; L_=46*px; d=np.array([math.cos(th),-math.sin(th)]); o=np.array([bx,by])+np.array([0,84])*q*1.2; e=o+d*L_*(1+.62*q)*ss(.1,.8,u); v=np.array([-d[1],d[0]]); blend(im,lines([[o,e],[e-d*24+v*14,e,e-d*24-v*14],[o+v*12,o-v*12]],5.4),RED)
    big(im,'高さ',84,150,190,1.,ss(.5,.8,u)*(1-.55*q),INK,PAP); q>0 and wbar(im,60,240,192,ss(2.0,2.4,u),RED,6.); big(im,'大きさ',118,1080,420,1+.16*max(0,1-abs(u-3.1)/.16),ss(2.9,3.1,u),RED,PAP); midl(im,'の順番かもしれない',32,1080,494,ss(3.2,3.5,u),INK,800); label(im,'博物館の学芸員の話をもとに作図',17,40,40,1,INK,600); return im
def g_waku(p,u,n,s):
    im=paper(); Y=520.
    f=1-ss(1.95,2.3,u)
    if f>0: 
        k=ss(.1,1.2,u); P=np.array(yuka(640,420,760,330)); c_=P.mean(0); P=c_+(P-c_)*k; fillp(im,P,(206,74,50),.55*f); blend(im,lines([np.r_[P,P[:1]]],3.)*.9*f,RED); big(im,'広さの、順？',120,640,170,1.,ss(.5,.8,u)*f,INK,PAP)
    for i,(k,nm,x,sc,t0,w_) in enumerate((('E','寺',220,3.55,2.25,'大仏殿'),('T','神社',640,5.4,2.75,'出雲'),('F','宮殿',1060,5.6,3.2,'大極殿'))):
        e=eo((u-t0)/.45)
        if e<=0: continue
        y=40*(1-e); bx=[(x-190,92+y),(x+190,92+y),(x+190,590+y),(x-190,590+y)]; fillp(im,bx,(252,249,242),.75*e); t=np.zeros((H,W,3),np.float32)+PAP; oku(t,k,x-(50 if k=='T' else 0),Y+y,sc,1.); m=((xx>x-186)&(xx<x+186)&(yy>150)&(yy<586)).astype(np.float32)[...,None]*e; im=im*(1-m)+np.minimum(im,t*1.02)*m; blend(im,lines([[(x-186,Y+y),(x+186,Y+y)]],1.6)*e*.7,INK); blend(im,lines([bx+[bx[0]]],3.)*e,INK); midl(im,nm,54,x,96+y,e,INK,800); g=ss(4.0+.3*i,4.25+.3*i,u); g>0 and blend(im,lines([circ(x,382,176,g)],5.)*.9,RED); midl(im,w_,28,x,Y+22+y,e,INK,700)
    big(im,'一つずつ、選んだだけ？',62,640,652,1.,ss(4.7,4.95,u),RED,PAP); return im
@functools.lru_cache(None)
def tabi():
    """旅の僧の後ろ姿(影)。高さ1の図形"""
    P=[(-.03,.99),(.03,.99),(.14,.935),(.215,.885),(.20,.872),(.07,.872),(.075,.845),(.15,.80),(.185,.70),(.215,.56),(.235,.45),(.205,.43),(.19,.40),(.20,.24),(.215,.13),(.12,.118),(.105,.03),(.13,.0),(.035,.0),(.04,.10),(.0,.115),(-.04,.10),(-.035,.0),(-.13,.0),(-.105,.03),(-.12,.118),(-.215,.13),(-.20,.24),(-.19,.40),(-.205,.44),(-.235,.46),(-.21,.58),(-.18,.70),(-.15,.80),(-.075,.845),(-.07,.872),(-.20,.872),(-.215,.885),(-.14,.935)]; return np.array(P)
def jkage(im,x,Y,h,u,a=1.):
    P=tabi(); sw=.006*np.sin(u*1.7+P[:,1]*5)*(P[:,1]<.45)*(1-P[:,1]); q=np.c_[x+(P[:,0]+sw)*h,Y-P[:,1]*h]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(q*16)],255,cv2.LINE_AA,4); sx=x+.25*h; cv2.line(m,(int((sx)*16),int((Y-.92*h)*16)),(int((sx+.03*h)*16),int((Y+.01*h)*16)),255,max(3,int(.014*h)),cv2.LINE_AA,4); fur=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.); rim=np.clip(fur-np.roll(cv2.GaussianBlur(fur,(0,0),2.5),(5,-4),(0,1)),0,1); im[:]=im*(1-fur[...,None]*a)+np.array([27,29,32],np.float32)*(1+.25*nz(61,12))[...,None]*fur[...,None]*a; im+=rim[...,None]*np.array([150,122,88],np.float32)*.8*a
def kumo(im,c,u,seed=35,sx=.9,sy=.45,v=.02,col=(212,204,192)): t=LK.noise(seed,H,W,sx,sy,-v*u,.02*math.sin(u*.3),1.75); q=np.clip(t*.5*np.minimum(1,c*2.2)+c,0,1); im[:]=im*(1-q[...,None])+np.array(col,np.float32)*(1+.05*np.clip(t,-1,1))[...,None]*q[...,None]
def g_jaku(p,u,n,s):
    im=crop(jp(edl.z,600+min(80,u*11)),1.95+.12*p,.43,.38); kumo(im,np.clip(.10+.42*np.exp(-((yy-330)/60)**2)*ss(-1,4,u)-.20*np.exp(-((yy-180)/90)**2),0,1),u,v=.03); g=np.clip((yy-560-10*np.sin(xx/90)-6*np.sin(xx/31))/10,0,1); im=im*(1-g[...,None])+np.array([44,44,42],np.float32)*(1+.3*nz(62,5)+.2*nz(63,40))[...,None]*g[...,None]; jkage(im,960-10*p,628,430,u); return im
def g_chigi(p,u,n,s):
    im=crop(jp(edl.z,505+min(20,u*4.5)),1.95-.10*p,.555,.20); im=im*.86+30; h=150+70*p; kumo(im,np.clip(1.15*(1-1/(1+np.exp((yy-h-110)/34)))+.12-.10*np.exp(-((xx-610)/170)**2),0,1),u,37,.8,.5,.05,(222,216,206)); kumo(im,np.clip(.55*np.exp(-((yy-(300-40*u))/80)**2)*np.clip((xx-150)/500,0,1)-.1,0,1),u,41,.7,.4,.07,(228,222,212)); c_=np.array([38,36,38],np.float32)
    for i,ch in enumerate('雲にわけ入る'): label(im,ch,58,1130,90+i*70,ss(.5+.14*i,.75+.14*i,u),c_,800)
    for i,ch in enumerate('ちぎのかたそぎ'): label(im,ch,58,1030,170+i*70,ss(1.9+.12*i,2.15+.12*i,u),c_,800)
    label(im,'寂蓮の歌より',20,1040,682,ss(2.6,2.9,u),c_,700); return im
def g_yure(p,u,n,s):
    im=jp(edl.z,800).copy(); im[:, :330]=paper()[:, :330] if False else im[:, :330]; a=(3.+9*ss(2.9,4.6,u)); mx=xx+a*np.sin(yy/70+u*2.4)*np.clip((620-yy)/400,0,1); my=yy+a*.35*np.sin(xx/80-u*2.1); im=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); k=ss(3.0,4.6,u); w=np.clip(nz(4,90)*.35+.5-1.3+1.35*k,0,.72)[...,None]; im=im*(1-w)+paper()*w
    for t0,s_,x,y in((.1,'言い伝え',900,170),(.95,'歌',1010,280)): big(im,s_,80,x,y,1+.14*max(0,1-abs(u-t0-.12)/.16),ss(t0,t0+.12,u),INK,PAP)
    label(im,'48の出どころ',26,800,96,ss(0,.3,u),RED,800); return im
CP={'4-5':('口遊（くちずさみ）　970年','本の姿と文字の並びはイメージ'),'4-12':('',''),'4-14':('謎4の答え　言い伝えと、歌','復元イメージ')}; CP.pop('4-12')

# ---- 第5章の図 ----
def tomaru(im,x,y,r,a=1.,col=(214,192,158),k=0): fillp(im,circ(x,y,r),col,.95*a); blend(im,lines([circ(x,y,r)],2.4)*a,INK); blend(im,lines([circ(x,y,r*q,1,w=r*.012,s=k+q*9) for q in np.linspace(.15,.88,max(2,int(r/9)))],1.)*.45*a,INK)
def g_maruta(p,u,n,s):
    im=jp(edl.z,790).copy(); im[:, :330]=im[:, :330]; t=(u-.25)/.62; y=596-520*max(0,1-t)**2*(t<1) if t>0 else -200; sh=7*math.exp(-6*max(0,u-.87))*math.sin((u-.87)*60) if u>.87 else 0
    if t>0: x0,L_=600,330; blend(im,cv2.GaussianBlur(cv2.ellipse(np.zeros((H,W),np.float32),(x0+L_//2,622),(L_//2+10,11),0,0,360,1.,-1),(0,0),7)*.55*min(1,max(0,t))**3,INK); fillp(im,[(x0,y-26),(x0+L_,y-22),(x0+L_,y+22),(x0,y+26)],(176,130,88),.96); blend(im,lines([[(x0,y-26),(x0+L_,y-22)],[(x0,y+26),(x0+L_,y+22)]]+[[(x0+20+i*7,y-18+i*5),(x0+L_-30-i*13,y-15+i*4.4)] for i in range(8)],1.8)*.8,INK); q=circ(0,0,1); fillp(im,np.c_[x0+q[:,0]*11,y+q[:,1]*26],(222,200,164),1.); blend(im,lines([np.c_[x0+q[:,0]*11*k_,y+q[:,1]*26*k_] for k_ in(1,.66,.33)],1.8)*.9,INK)
    for i in range(14):
        a=max(0,1-(u-.87)/.7)*(u>.87); blend(im,lines([circ(600+i*26,612-14*(u-.87)*((i*7)%5+1)/2,3+4*(1-a),1)],1.6)*a*.5,INK)
    label(im,'1988年　季刊大林の復元案',22,112,664,ss(2.4,2.8,u),INK,700); return cv2.warpAffine(im,np.float32([[1,0,0],[0,1,sh]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def g_nami(p,u,n,s): return LK.seafog(ex(f'/root/iz5/r/s{min(57,int(round(u*21))):03d}.exr'),n,u)
ZP=[(.02,.40),(.03,.62),(.06,.74),(.12,.80),(.20,.82),(.30,.90),(.42,.95),(.56,.93),(.64,.86),(.67,.97),(.76,1.0),(.86,.94),(.90,.80),(.905,.62),(.925,.44),(.945,.28),(.985,.18),(.975,.14),(.93,.17),(.895,.28),(.87,.44),(.83,.52),(.78,.50),(.74,.47),(.73,.30),(.735,.03),(.745,.0),(.63,.0),(.625,.05),(.63,.30),(.60,.38),(.40,.37),(.31,.40),(.305,.28),(.31,.04),(.32,.0),(.20,.0),(.20,.05),(.19,.30),(.15,.44),(.09,.56),(.06,.50),(.055,.36)]
def zou(im,x,y,h,a=1.,col=INK): q=np.array(ZP); fillp(im,np.c_[x+(q[:,0]-.5)*h*1.35,y-q[:,1]*h],col,a)
def g_zou(p,u,n,s):
    im=paper(); k=ss(5.0,6.6,u); th=math.radians(9)*(1-2*ss(5.25,8.2,u)*.5)*(1 if u<8.4 else 1)-math.radians(0); th=math.radians(10)*(1-ss(5.3,8.3,u)); cx,cy=640.,430.; L_=420.; d=np.array([math.cos(th),-math.sin(th)]); A_=np.array([cx,cy])-d*L_; B_=np.array([cx,cy])+d*L_
    g=ss(.1,.6,u); blend(im,lines([[(cx-70,656),(cx,cy),(cx+70,656),(cx-70,656)]],4.)*g,INK); blend(im,lines([[A_,B_]],9.)*g,INK); fillp(im,circ(cx,cy,13),(176,40,28),g)
    pl=lambda P,w:[(P[0]-w,P[1]+118),(P[0]+w,P[1]+118)]
    for P,w in((A_,170),(B_,180)): blend(im,lines([[P,(P[0]-w,P[1]+118)],[P,(P[0]+w,P[1]+118)]],2.)*g,INK); blend(im,lines([pl(P,w)],6.)*g,INK)
    y=A_[1]+115; h=eo((u-1.3)/.6)
    if h>0:
        yy_=y-30*(1-h)*8; w=150; fillp(im,[(A_[0]-w,yy_-62),(A_[0]+w,yy_-62),(A_[0]+w,yy_),(A_[0]-w,yy_)],(182,136,94),.95*h); blend(im,lines([[(A_[0]-w,yy_-62),(A_[0]+w,yy_-62),(A_[0]+w,yy_),(A_[0]-w,yy_),(A_[0]-w,yy_-62)]]+[[(A_[0]-w+8+i*9,yy_-52+i*8),(A_[0]+w-12-i*14,yy_-52+i*8)] for i in range(6)],1.8)*h,INK)
    y=B_[1]+115; c_=int(30*np.clip((u-5.35)/2.5,0,1)+.001)
    for i in range(c_): r_,q=divmod(i,10); zou(im,B_[0]-158+q*35,y-r_*30-1,28,1.,(52,46,44) if r_%2==0 else (92,82,76))
    big(im,'約195トン',110,350,120,1+.14*max(0,1-abs(u-3.5)/.17),ss(3.3,3.5,u),RED,PAP); midl(im,'屋根を支える柱 1本（大林組の計算）',22,350,186,ss(3.5,3.8,u),INK,700); c_>0 and big(im,f'ゾウ {c_}頭',84,960,120,1.,ss(5.3,5.5,u),INK,PAP); label(im,'ゾウ1頭 約6.5トンとして',18,860,176,ss(6.4,6.8,u),INK,600); return im
def g_shin(p,u,n,s):
    """3本の芯と、まわりの木と、鉄の輪(断面)"""
    im=paper(); cx,cy,R=440.,360.,250.; n0=14
    for i in range(n0):
        k=eo((u-3.75-.085*i)/.4)
        if k>0: a=2*math.pi*i/n0+.2; d=R-34+260*(1-k); tomaru(im,cx+d*math.cos(a),cy+d*math.sin(a),43,k,(228,212,184),i)
    for i in range(3):
        k=eo((u-1.45-.22*i)/.5)
        if k>0: a=math.radians(90+120*i); d=112+340*(1-k); tomaru(im,cx+d*math.cos(a),cy-d*math.sin(a),97,k,(202,166,122),i*3)
    k=ss(5.55,6.2,u)
    if k>0: r_=R+18+120*(1-eo((u-5.55)/.65)); blend(im,lines([circ(cx,cy,r_)],13.)*k,(74,70,70)); blend(im,lines([circ(cx,cy,r_+7),circ(cx,cy,r_-7)],1.6)*k,INK)
    y=(170,330,490); T_=((1.6,'芯は、太い丸太 3本',INK),(3.85,'まわりに、木を足す',INK),(5.9,'鉄の輪で、締める',RED))
    for (t0,s_,c_),y_ in zip(T_,y): e=ss(t0,t0+.25,u); big(im,s_,54,970,y_,1+.12*max(0,1-abs(u-t0-.2)/.15),e,c_,PAP)
    label(im,'復元案の想定（上から見た断面の模式図）',19,112,672,1,INK,600); return im
def pole(im,x,yb,h,w,a=1.): fillp(im,[(x-w/2,yb),(x+w/2,yb),(x+w*.42,yb-h),(x-w*.42,yb-h)],(186,142,100),.96*a); blend(im,lines([[(x-w/2,yb),(x-w*.42,yb-h),(x+w*.42,yb-h),(x+w/2,yb)]]+[[(x+w*q*.9,yb-4),(x+w*q*.76,yb-h+4)] for q in(-.3,-.1,.12,.3)],1.8)*.85*a,INK)
def g_nagasa(p,u,n,s):
    im=paper(); k=11.4; G_=560.; x=470.; ud=ss(4.3,5.6,u); h=42*k*ss(.6,3.0,u); q=np.clip((yy-G_)/2,0,1); blend(im,q*(.30+.06*nz(71,18)).clip(0,.6),np.array([120,88,60],np.float32)); hd=3*k*ud; ho=ss(4.0,4.5,u)
    if ho>0: fillp(im,[(x-44,G_),(x+44,G_),(x+38,G_+3*k*ho+6),(x-38,G_+3*k*ho+6)],PAP,.95)
    pole(im,x,G_+hd,h+hd,34); [blend(im,lines([[(x-19,G_-t*k),(x+19,G_-t*k)]],5.)*(h>t*k),(60,56,56)) for t in range(3,42,5)]
    blend(im,lines([[(0,G_),(x-44,G_)],[(x+44,G_),(W,G_)]] if ho>0 else [[(0,G_),(W,G_)]],2.6),INK); b,q_=hito(x-120,G_,1.7*k); fillp(im,b,(40,33,30),.95); fillp(im,q_,(40,33,30),.95); label(im,'人',18,x-128,G_+8,1,INK,700)
    X=x+90; blend(im,lines([[(X,G_),(X,G_-h)],[(X-10,G_-h),(X+10,G_-h)],[(X-10,G_),(X+10,G_)]],2.6),RED); m_=int(round(h/k)); big(im,f'約{m_}m',128,850,250,1+.12*max(0,1-abs(u-3.0)/.17),ss(.7,.9,u),RED,PAP); midl(im,'いちばん長い柱',28,850,330,ss(.7,1.,u),INK,800)
    e=ss(4.6,5.1,u); blend(im,lines([[(X,G_),(X,G_+3*k*ud)],[(X-10,G_+3*k*ud),(X+10,G_+3*k*ud)]],2.6)*e,RED); big(im,'土の中へ 約3m',64,850,G_+60,1+.12*max(0,1-abs(u-5.2)/.17),ss(5.0,5.2,u),RED,PAP); label(im,'復元案の想定',19,40,682,1,INK,600); return im
def g_tejun(p,u,n,s):
    im=paper(); st=((1.45,2.35),(2.35,4.9),(5.2,8.6)); k=0 if u<3.25 else 1 if u<5.0 else 2; G_=560.; q=np.clip((yy-G_)/2,0,1); blend(im,q*(.30+.06*nz(71,18)).clip(0,.6),np.array([120,88,60],np.float32)); hx=520.; fillp(im,[(hx-40,G_),(hx+40,G_),(hx+34,G_+58),(hx-34,G_+58)],PAP,.95); blend(im,lines([[(0,G_),(hx-40,G_),(hx-34,G_+58),(hx+34,G_+58),(hx+40,G_),(W,G_)]],2.6),INK)
    # 階段の足場(右)
    fx=[(1240,G_),(760,G_-250),(700,G_-250),(700,G_)]; blend(im,lines([fx]+[[(1240-60*i,G_-31*i),(1240-60*i,G_)] for i in range(1,9)]+[[(1240-60*i,G_-31*i+9),(1240-60*(i+1),G_-31*(i+1)+9)] for i in range(8)],2.2)*.8,INK)
    L_=400.; d_=ss(3.3,4.6,u); up=ss(5.35,8.0,u); an=math.radians(6+16*d_+68*up); bx=hx+18*(1-d_)-6*up; by=G_-20+72*d_; bx-=120*(1-d_); d=np.array([-math.cos(an),-math.sin(an)]); v=np.array([-d[1],d[0]]); o=np.array([bx,by]); c_=[o+v*15,o+d*L_+v*12,o+d*L_-v*12,o-v*15]; fillp(im,c_,(186,142,100),.97); blend(im,lines([c_+[c_[0]],[o+v*4,o+d*L_+v*3],[o-v*7,o+d*L_-v*5]],2.2),INK); tip=o+d*(L_-14)
    r_=ss(1.4,2.3,u)
    if r_>0:
        blend(im,lines([circ(tip[0],tip[1],20,r_)],4.)*1.,RED); e=np.array([760.,G_-262]); t=np.linspace(0,1,40)[:max(2,int(40*ss(2.2,3.2,u)))]; sag=70*(1-up); P=np.c_[tip[0]+(e[0]-tip[0])*t,tip[1]+(e[1]-tip[1])*t+sag*np.sin(np.pi*t)]; u>2.2 and blend(im,lines([P],3.6),RED); f=ss(3.0,3.3,u); u>3. and blend(im,lines([[e,(1190,G_-36)]],3.6)*f,RED)
        for i in range(9): x=800+i*42+14*up*3; b,q_=hito(x,G_-250+(x-760)*.52+4,40); fillp(im,b,(40,33,30),.95*f); fillp(im,q_,(40,33,30),.95*f)
    for i,(t0,s_) in enumerate(((1.4,'綱を、通す'),(3.3,'根元を、穴へ'),(5.25,'階段から、引き起こす'))): a=ss(t0,t0+.2,u)*(1-ss(((3.2,5.1,99)[i]),((3.2,5.1,99)[i])+.2,u)); big(im,f'{"①②③"[i]} {s_}' if False else s_,92,640,120,1+.12*max(0,1-abs(u-t0-.18)/.16),a,INK if i<2 else RED,PAP); fillp(im,circ(330 if i<2 else 200,120,1),PAP,0)
    a=ss(.1,.35,u)*(1-ss(1.2,1.4,u)); big(im,'クレーンは、ない',92,640,120,1.,a,INK,PAP); label(im,'復元案の想定をもとにした模式図',19,40,682,1,INK,600); return im
def g_kazu(p,u,n,s):
    im=paper(); f=lambda t0,t1:ss(t0,t1,u)
    for i,(t0,t1,lab,v,fm,y) in enumerate(((1.9,2.5,'工期',6,lambda v:f'{int(round(v))}年',170),(3.4,4.8,'のべ人数',126700,lambda v:f'{int(round(v/100))*100/10000:.2f}'.rstrip('0').rstrip('.')+'万人' if v<126650 else '12万6,700人',360),(5.5,6.9,'費用',122,lambda v:f'約{int(round(v))}億円',550))):
        a=ss(t0,t0+.2,u)
        if a<=0: continue
        midl(im,lab,36,240,y-26,a,INK,800); big(im,fm(v*eo((u-t0)/(t1-t0))),124,740,y,1+.10*max(0,1-abs(u-t1)/.17),a,RED,PAP); blend(im,lines([[(130,y+84),(130+1020*a,y+84)]],1.6)*.6,INK)
    midl(im,'いまの労働条件で、見積もると',44,640,34,ss(.1,.4,u)*(1-ss(1.75,1.95,u)*.0),INK,800); label(im,'大林組の試算（当時）',19,40,682,1,INK,600); return im
def g_kaze(p,u,n,s):
    st=int(s['a']); im=jp(edl.z,790).copy(); t=u+(5.4 if st else 0); g=ss(.7,2.0,t)*(1-.0*st); sw=6*g*math.sin(t*3.4)*(1-.7*(ss(1.,1.8,u) if st else 0)); w_=np.clip((600-yy)/420,0,1)*np.clip((xx-250)/60,0,1); im=cv2.remap(im,(xx-sw*w_).astype(np.float32),yy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if st==0 or u<1.4:
        a=(g if st==0 else 1-ss(.9,1.4,u))
        for i in range(9): y=130+i*48; x=((t*560+i*237)%1500)-300; q=np.linspace(0,1,30); P=np.c_[x+q*230,y+9*np.sin(q*7+t*3+i)]; blend(im,lines([P,[P[-1]+[-20,-11],P[-1],P[-1]+[-20,11]]],3.4)*a*.85,np.array([70,120,160],np.float32)); 
    if st==0:
        big(im,'風と、地震は？',80,960,130,1.,ss(.75,1.,u)*(1-ss(2.5,2.7,u)),INK,PAP); big(im,'それも、計算した',72,965,130,1.,ss(2.75,2.95,u),RED,PAP)
        if 1.5<u<2.6: sx=5*math.sin(u*70); im=cv2.warpAffine(im,np.float32([[1,0,sx],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    else:
        a=ss(.4,.9,u)*(1-.75*ss(2.4,2.8,u)); m=np.clip((205-im.mean(-1))/120,0,1)*(xx>380)*(yy<560)*np.clip((760-xx)/200,0,1); blend(im,m*a*.8,np.array([40,140,84],np.float32)); big(im,'木の強さは、おおむね足りる',45,965,130,1.,ss(.5,.75,u)*(1-ss(2.3,2.5,u)),np.array([30,120,70],np.float32),PAP); b=ss(2.5,2.8,u); pu=.7+.3*math.sin(u*9)
        if b>0:
            for x in(455,492,531,570): 
                for y in(388,452): blend(im,lines([circ(x+(y-388)*.02,y,11+3*pu)],4.)*b*pu,RED); fillp(im,circ(x+(y-388)*.02,y,5),(220,60,40),b*pu)
            big(im,'弱点は、継ぎ目',82,965,130,1+.12*max(0,1-abs(u-2.75)/.17),ss(2.6,2.75,u),RED,PAP)
    label(im,'大林組の検討をもとにした模式図',19,40,682,1,INK,600); return im
def g_kumi(p,u,n,s):
    """柱、床、屋根。同じ場所で、組み上がっていく"""
    T_=(0,1.35,2.75,3.9); out=None
    for i in range(4):
        k=1. if i==0 else ss(T_[i]-.22,T_[i]+.22,u)
        if k<=0: continue
        I,al,Z=ex(f'/root/iz10/r/組{i+1}.exr'); im=kumi_g(i,n%3); im=crop(im,1.20+.02*u,.45,.46); out=im if out is None else out*(1-k)+im*k
    r_=np.random.default_rng(int(u*24)); 
    if .6<u<1.9:       # 冬の雪
        a=math.sin((u-.6)/1.3*math.pi); q=np.random.default_rng(3); X=(q.uniform(0,W,420)+u*60*q.uniform(.5,1.5,420))%W; Y=(q.uniform(0,H,420)+u*q.uniform(130,320,420))%H; m=np.zeros((H,W),np.uint8); [cv2.circle(m,(int(x*8),int(y*8)),int(8*z_),255,-1,cv2.LINE_AA,3) for x,y,z_ in zip(X,Y,q.uniform(1,3.2,420))]; blend(out,m.astype(np.float32)/255*a*.8,WHT)
    for i,s_ in enumerate(('柱が、立つ','床が、張られる','屋根が、葺かれる')): t0=(.05,1.5,2.75)[i]; big(out,s_,76,945,130,1+.1*max(0,1-abs(u-t0-.18)/.16),ss(t0,t0+.2,u)*(1-ss((1.35,2.55,99)[i],(1.35,2.55,99)[i]+.2,u)),np.array([255,252,244],np.float32),BLK)
    return out
@functools.lru_cache(16)
def kumi_g(i,sd):
    I,al,Z=ex(f'/root/iz10/r/組{i+1}.exr'); h,w=al.shape; sc=h/900.; M=np.array(json.load(open('/root/iz10/r/組.json'))[0]); J_=LK.dawn((I*1.1,al,np.where(al>0,Z*.30,Z)),sd,0) if i==0 else film(yuhi(M,28,h,w,0,I,Z,al,'Y',1.2,.62),sd,exp=.12,bloom=.28,con=1.16,sat=(.9,.75,1.,1.05)[i],vig=.3).astype(np.float32); return J_
CP={'5-3':('1110年　稲佐の浜','伝わる話をもとにした想像図'),'5-9':('階段から、綱で引き起こす','復元案の想定をもとにした再現CG'),'5-10':('階段の上から、綱を引く','想像図'),'5-14':('組み上がる神殿','復元イメージ'),'5-15':('神殿の前','復元イメージ'),'5-17':('完成した神殿','復元イメージ')}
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
    if s['k']=='R' and s['d'] in 'KL':
        f=int(round(s['a']+(s['b']-s['a'])*(m-s['f0'])/max(1,s['f1']-s['f0']-1))); u=(m-s['f0'])/24; c_=(255,236,214)
        if s['d']=='K' and u>2.45: suji(im,'K',f,(-12.1,-.45,32.4),(12.1,-.45,32.4),max(.01,ss(2.45,3.2,u)),c_)
        if s['d']=='L':
            a=ss(1.0,1.5,u); b=ss(1.9,2.4,u)
            if a>0: q=suji(im,'L',f,(-.45,-.02,1.70),(.45,-.02,1.70),max(.01,a),c_,3.,(0,0,.05)); big(im,'約90cm',58,q[0],q[1]-44,1.,a,np.array([255,246,232],np.float32),BLK)
            if b>0: q=suji(im,'L',f,(-.58,-.02,.28),(-.58,-.02,1.58),max(.01,b),c_,3.,(.05,0,0)); big(im,'約130cm',58,250,350,1.,b,np.array([255,246,232],np.float32),BLK)
            cap(im,'横の木の切り口',ss(.4,.8,u),632); label(im,'復元イメージ',16,112,672,ss(.4,.8,u))
    if l['id'] in CP: q=ss(.4,.9,(m-(104 if l['id']=='3-7' else 0))/24)*(1-ss(l['n']/24-.5,l['n']/24-.1,m/24)); cap(im,CP[l['id']][0],q,632); label(im,CP[l['id']][1],16,112,672,.92*q)
    if s['k']=='R' and s['d'] in 'OQ': label(im,'復元イメージ',16,112,672,1.)
    if l['id']=='5-16': u=m/24; k_=min(1,max(0,(cam('N',min(695,m))[0][1,3]+117.6)/109)); a=ss(1.2,1.8,u)*(1-ss(18.8,19.6,u)); a>0 and (label(im,f'{int(170*k_)}段',46,1010,590,a,WHT,800),label(im,f'足もとの高さ {30.4*k_:.0f}m',22,1010,650,a,WHT,700)); label(im,'復元イメージ',16,112,672,ss(.4,.9,u))
    telop(im,l,m)
    if n<14: im*=ss(-2,13,n)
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
