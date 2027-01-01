"""2章のコマを仕上げて f/ に書く。 comp2.py 始め 終わり [飛ばし]"""
import sys,os,json,types
from draw import *
import OpenEXR
from film import film
from plan import *
KC={}
def cam(f):
    """キーのコマのカメラを読み、間はなめらかにつなぐ"""
    if f in KC: return KC[f]
    p=f'k/{f:04d}.json'
    if os.path.exists(p): M,l=json.load(open(p)); r=(np.array(M),l)
    else:
        a,b=next(c for c in CUT.values() if c[0]<=f<c[1]); K=[k for k in KS if a<=k<b]; i=max(k for k in K if k<=f); j=min(k for k in K if k>f); (A_,l0),(B_,l1)=cam(i),cam(j); t=(f-i)/(j-i); M=A_*(1-t)+B_*t; U_,_,Vt=np.linalg.svd(M[:3,:3]); M[:3,:3]=U_@Vt; r=(M,l0+(l1-l0)*t)
    KC[f]=r; return r
KS=keys()
class _A(dict):
    def __missing__(s,k): s[k]=list(cam(int(k))); return s[k]
src=open('warp.py').read().replace("from keys_list import CUTS,keys","").replace("A=json.load(open('k/all.json'))",""); warp=types.ModuleType('w'); warp.__dict__['A']=_A(); exec(src,warp.__dict__); C={}
ss_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)).astype(np.float32)
def L(f):
    if f not in C:
        for g_ in [g_ for g_ in C if g_<f-8]: del C[g_]
        I,Z=warp.load(f)
        if any(CUT[k][0]<=f<CUT[k][1] for k in('2-1','2-6')):      # 遠くの木を、レンズのぼけでやわらげる
            m=np.clip((Z-15)/8,0,1).astype(np.float32); s_=5.; b=cv2.GaussianBlur(I*m[...,None],(0,0),s_)/np.maximum(cv2.GaussianBlur(m,(0,0),s_),1e-3)[...,None]; I=I*(1-m[...,None])+b*m[...,None]
        if f>=CUT['2-11'][0]: I=I*(1-ss_(14,24,Z))[...,None]      # 地面より上と遠くは、暗闇のまま
        C[f]=(I,Z)
    return C[f]
def base(n):
    a=max(k for k in KS if k<=n)
    if a==n: return L(n)[0]
    b=min(k for k in KS if k>n); return warp.between(n,a,b,*L(a),*L(b))
def project(f,P):
    M,lens=cam(f); q=(np.linalg.inv(M)@np.c_[np.array(P,float),np.ones(len(P))].T).T; z=np.maximum(-q[:,2],.02); k=W*lens/36; return np.c_[q[:,0]/z*k+W/2,-q[:,1]/z*k+H/2]
GR={'2-1':(.50,.92,1.16),'2-2':(.50,.95,1.16),'2-3':(.45,.92,1.18),'2-4':(.62,.92,1.18),'2-6':(.42,.95,1.16),'2-8':(.42,.95,1.16),'2-9':(.05,.90,1.20),'2-11':(.75,.80,1.18)}
def shot(n,k): e,s,c=GR[k]; return film(base(n),n,exp=e,bloom=.20,con=c,sat=s,vig=.36,grain=.013).astype(np.float32)
# ---- 図 ----
LR=.675; OFF=.78; TH=np.linspace(0,2*np.pi,181); r_=np.random.default_rng(4)
def paper(n):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); return np.tile(PAP,(H,W,1))*(1-.055*np.clip(np.hypot((xx-W/2)/W*2,(yy-H/2)/H*1.5)-.5,0,1))[...,None]
PHS=r_.uniform(0,6.28,(4,40,3))
def wob(i,j,a,amp): p=PHS[i%4,j%40]; return amp*(np.sin(2*a+p[0])+.6*np.sin(3*a+p[1])+.4*np.sin(7*a+p[2]))
def ringlog(im,cx,cy,r,i,a,rings=13,crk=True):
    """木口の墨絵。r:半径(画素)"""
    if a<=0: return
    m=np.zeros((H*2,W*2),np.uint8); o=np.c_[cx+r*np.cos(TH),cy+r*np.sin(TH)]; cv2.fillPoly(m,[np.int32(o*2)],255); blend(im,cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255*.10*a,np.array([120,72,40],np.float32)); ps=[]
    for j in range(1,rings): q=r*(j/rings)**.85; w=q+wob(i,j,TH,r*.012*(1-.5*j/rings)); ps.append(np.c_[cx+w*np.cos(TH),cy+w*np.sin(TH)])
    blend(im,lines(ps,.9)*.38*a,INK); cs=[]
    if crk:
        for j in range(5): b=PHS[i%4,30+j,0]; t=np.linspace(.12+.1*(j%3),.55+.09*(j%5),12); cs.append(np.c_[cx+r*t*np.cos(b+.10*np.sin(t*9+j)),cy+r*t*np.sin(b+.10*np.sin(t*9+j))])
        blend(im,lines(cs,1.6)*.75*a,INK)
    blend(im,lines([o],2.4)*.95*a,INK)
def trio(cx,cy,k): return [(cx+OFF*k*math.cos(math.radians(90+120*i)),cy-OFF*k*math.sin(math.radians(90+120*i)),LR*k) for i in range(3)]
def arc(im,cx,cy,r,h,col,w=2.2): 
    if h>0: t=np.linspace(-np.pi/2,-np.pi/2+2*np.pi*h,200); blend(im,lines([np.c_[cx+r*np.cos(t),cy+r*np.sin(t)]],w)*.95,col)
def dim(im,x0,x1,y,h,col,w=1.8,tick=8):
    """寸法線。まんなかから左右へのびる"""
    if h<=0: return
    c=(x0+x1)/2; a,b=c+(x0-c)*h,c+(x1-c)*h; ps=[[(a,y),(b,y)],[(a,y-tick),(a,y+tick)],[(b,y-tick),(b,y+tick)]]; m=lines(ps,w)
    if col is WHT or col is RDL: shad(im,m,.55)
    blend(im,m*.95,col)
def mid(im,tx,sz,x,y,a,col,w=700,sh=False): m=T(tx,sz,w); label(im,tx,sz,x-m.shape[1]/2,y,a,col,w,sh)
def fin(im,n): return np.clip(grain(im,n)+.5,0,255).astype(np.uint8)
S0=1280*30/36/4.70      # 2-4 の終わりの絵と同じ縮尺 (画素/m)
LAST=None
def f25(n,u,T_):
    global LAST
    im=paper(n); h=ss(.5,1.9,u); k=S0+(158-S0)*h; cx,cy=640+20*h,360-14*h; cy0=cy+.19*k      # 束の中心
    for i,(x,y,r) in enumerate(trio(cx,cy0,k)): ringlog(im,x,y,r,i,1)
    x,y,r=trio(cx,cy0,k)[1]; g=ss(2.7,3.4,u); dim(im,x-r,x+r,y,g,RED,2.2); 
    if g>0: q=np.zeros((H,W),np.float32); cv2.rectangle(q,(int(x-56),int(y-40)),(int(x+56),int(y-14)),1.,-1); blend(im,np.clip(cv2.GaussianBlur(q,(0,0),7)*1.15,0,1)*.93*ss(2.9,3.4,u),PAP); mid(im,'1.35m',30,x,y-50,ss(3.1,3.6,u),RED)
    label(im,'1本の太さ（最大）',19,cx-1.5*k-190,y-14,ss(2.9,3.5,u),INK,600,False)
    g=ss(4.9,6.2,u); arc(im,cx,cy0,1.5*k,g,RED,2.6); d=ss(5.9,6.5,u); xx=cx+1.5*k+46; 
    if d>0: blend(im,lines([[(xx,cy0-1.5*k*d),(xx,cy0+1.5*k*d)],[(xx-8,cy0-1.5*k*d),(xx+8,cy0-1.5*k*d)],[(xx-8,cy0+1.5*k*d),(xx+8,cy0+1.5*k*d)]],2.2)*.95,RED); label(im,'約3m',44,xx+18,cy0-38,ss(6.1,6.6,u),RED,700,False)
    ruler(im,-1.3,1,True); label(im,'1.35m × 3本 → 約3m',21,112,640,ss(6.2,6.7,u),INK,600,False); label(im,'発掘で確認',16,112,674,ss(6.2,6.7,u),INK,600,False)
    if u<.7:
        if LAST is None: LAST=shot(CUT['2-4'][1]-1,'2-4'); ruler(LAST,-1.3,1)
        a=ss(.05,.7,u); im=LAST*(1-a)+im*a
    return fin(im,n)
def f27(n,u,T_):
    im=paper(n); k=158.; cx,cy=905.,366.; a=ss(-.1,.5,u)
    for i,(x,y,r) in enumerate(trio(cx,cy+.0,k)): ringlog(im,x,y,r,i,a)
    arc(im,cx,cy,1.5*k,a if a>.99 else ss(0,.8,u),RED,2.4); mid(im,'約3m',38,cx,612,ss(.5,1.,u),RED); mid(im,'発掘された柱',20,cx,96,ss(.4,.9,u),INK,600)
    sx,sy=370.,cy; r=.435*k; b=ss(2.0,2.7,u); ringlog(im,sx,sy,r,3,b,9,False); mid(im,'いまの本殿の柱',20,sx,sy-r-58,b,INK,600); dim(im,sx-r,sx+r,sy+r+22,ss(3.3,3.9,u),RED,2.); mid(im,'87cm',34,sx,sy+r+34,ss(3.5,4.,u),RED)
    # 87cmの円を、約3mの中へ並べる
    for j in range(3):
        g=ss(4.7+j*.42,5.4+j*.42,u)
        if g<=0: continue
        tx=cx-1.5*k+r*(2*j+1); x=sx+(tx-sx)*g; y=sy-120*math.sin(math.pi*g)*(1-.2*j)
        q=np.c_[x+r*np.cos(TH),y+r*np.sin(TH)]
        m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[np.int32(q*2)],255); blend(im,cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255*.30*g,RED); blend(im,lines([q],2.)*.95*g,RED)
    ruler(im,-1.3,1,True); label(im,'太さ 3倍以上',21,112,640,ss(5.9,6.4,u),INK,600,False); im=im*ss(-.35,.25,u)+(PAP*.0)*(1-ss(-.35,.25,u)); return fin(im,n)
ERA=[('平安',794,1185),('鎌倉',1185,1336),('室町',1336,1573),('安土桃山',1573,1603),('江戸',1603,1868),('明治',1868,1912),('大正',1912,1926),('昭和',1926,1989),('平成',1989,2019)]
def yr(u): x=min(1,max(0,(u-1.1)/3.6)); return 2000-752*(x*x*x*(x*(6*x-15)+10))
def f210(n,u,T_):
    im=paper(n); y0=yr(u); px=3.4; cx=660.; Y=404.; X=lambda y:cx+(y-y0)*px; a=ss(-.1,.5,u); ps=[];pt=[]; lo,hi=int(y0-(cx-130)/px),int(y0+(W-cx)/px); fade=np.clip((np.arange(W)-112)/70,0,1).astype(np.float32)[None]*np.clip((W-20-np.arange(W))/70,0,1).astype(np.float32)[None]
    for y in range(lo//10*10,min(hi,2010)+1,10): (ps if y%100==0 else pt).append([(X(y),Y),(X(y),Y-(34 if y%100==0 else 22 if y%50==0 else 12))])
    E=min(X(2010),W); ps.append([(112,Y),(E,Y)]); blend(im,np.maximum(lines(ps,2.),lines(pt,1.2)*.75)*fade*a,INK)
    for y in range(lo//100*100,min(hi,2000)+1,100):
        x=X(y); f=a*float(np.clip((x-130)/60,0,1)*np.clip((W-40-x)/60,0,1)); f>0 and mid(im,str(y),19,x,Y-74,f*.85,INK,500)
    bands=[]
    for nm,p,q in ERA:
        x0,x1=max(118,X(p)),min(W-20,X(q))
        if x1-x0<8: continue
        if 118<X(p)<W-20: bands.append([(X(p),Y+10),(X(p),Y+52)])
        m=T(nm,20,600); f=a*float(np.clip((x1-x0-m.shape[1]-6)/20,0,1)); f>0 and mid(im,nm,20,(x0+x1)/2,Y+14,f,INK,600)
    if bands: blend(im,lines(bands,1.1)*.6*fade*a,INK)
    x=X(1744); f=a*float(np.clip((x-150)/80,0,1)*np.clip((W-90-x)/80,0,1))
    if f>0: blend(im,lines([[(x,Y),(x,Y-104)]],1.4)*.8*f,INK); mid(im,'いまの本殿 1744年',17,x,Y-136,f,INK,600)
    e=ss(4.5,5.2,u); t=np.zeros((80,80),np.uint8); cv2.fillPoly(t,[np.int32([(20,16),(60,16),(40,60)])],255,cv2.LINE_AA); t=cv2.resize(t,(40,40),interpolation=cv2.INTER_AREA).astype(np.float32)/255; stamp(im,t,cx-20,Y-150+0,RED,a); blend(im,lines([[(cx,Y-124),(cx,Y+4)]],2.4)*a,RED)
    s=str(int(round(y0))); 
    for j,ch in enumerate(s): m=T(ch,70,700); stamp(im,m,cx-88+j*41-m.shape[1]/2+20,Y-262,RED,a)      # 桁が動かないように、1字ずつ同じ幅で置く
    label(im,'年',34,cx+82,Y-208,a,RED,700,False)
    e=ss(5.2,5.9,u); mid(im,'1248年（鎌倉時代）の可能性が高い',27,cx,Y+92,e,INK,700); mid(im,'放射性炭素による年代測定',17,cx,Y+142,ss(5.9,6.5,u),INK,600); ruler(im,-1.3,a,True)
    d=ss(-.3,.3,u); im=im*d*(1-ss(T_-.45,T_-.02,u)); return fin(im,n)
CAPS={'2-1':('2000年4月',.9),'2-2':('4月5日',.6),'2-3':('4月22日',.8),'2-6':('復元イメージ',.5)}
def frame(n):
    k=next(k for k in CUT if CUT[k][0]<=n<CUT[k][1]); a_,b_=CUT[k]; u=(n-a_)/24; T_=(b_-a_)/24
    if k in('2-5','2-7','2-10'): return {'2-5':f25,'2-7':f27,'2-10':f210}[k](n,u,T_)
    im=shot(n,k)
    if k=='2-1': im*=ss(-.1,1.3,u)
    rl=-1.3
    if k=='2-8':
        for (bx,by),nm,t0,dx in(((0,6.1),'真ん中',2.55,-1),((0,0),'正面',3.55,-1),((7.3,0),'南東の角',5.0,1)):
            g=ss(t0,t0+.6,u)
            if g>0:
                t=np.linspace(-np.pi/2,-np.pi/2+2*np.pi*g,120); P=project(n,np.c_[bx+2.45*np.cos(t),by+2.45*np.sin(t),0*t-1.2]); m=lines([P],2.6); shad(im,m,.7); blend(im,m,RDL); c=project(n,[(bx+dx*2.6,by,-1.2)])[0]; m=T(nm,26,700); x=c[0]-m.shape[1]-6 if dx<0 else c[0]+8; label(im,nm,26,x,c[1]-24,ss(t0+.15,t0+.6,u),WHT,700)
        cap(im,'確認された柱 3か所',ss(1.6,2.1,u))
    if k=='2-6':
        g=ss(2.6,3.2,u); P=project(n,[(.85,1.92,.42),(-.85,1.92,.42)]); dim(im,P[0,0],P[1,0],P[0,1],g,RDL,2.2); 
        if g>0: mid(im,'約1.7m',25,P[:,0].mean(),P[0,1]-46,g,WHT,700,True)
        g=ss(3.9,4.5,u); P=project(n,[(1.40,-.39,1.12),(-1.40,-.39,1.12)]); dim(im,P[0,0],P[1,0],P[0,1],g,RDL,2.2)
        if g>0: mid(im,'約3m',30,P[:,0].mean(),P[0,1]-54,g,WHT,700,True)
    if k=='2-4': cap(im,'杉 3本で1本の柱',ss(8.2,8.7,u))
    if k in CAPS: cap(im,CAPS[k][0],ss(CAPS[k][1],CAPS[k][1]+.5,u))
    if k=='2-11': rl=-1.3+1.3*ss(1.,4.5,u); cap(im,'ここまでは、発掘で分かったこと',ss(4.9,5.5,u)*(1-ss(T_-1.,T_-.4,u)))
    ruler(im,rl,ss(.3,1.2,u) if k=='2-1' else 1,lab='−1.3m' if k=='2-1' else '0m' if k=='2-11' and u>4.4 else None,la=ss(1.2,1.7,u)*(1-ss(4.5,5.,u)) if k=='2-1' else ss(4.4,4.8,u))
    if k=='2-9': im*=ss(-.25,.35,u)
    if k=='2-11': im*=ss(-.1,.7,u)*(1-ss(T_-1.1,T_-.1,u))
    return np.clip(im+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 1; cv2.setNumThreads(1)
    for n in range(a,b,st): cv2.imwrite(f'f/{n:04d}.jpg',frame(n)[...,::-1],[1,97])
