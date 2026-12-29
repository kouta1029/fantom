"""1280x720の座標で書いた組み立ての台本を、そのまま1920x1080で動かす層。
 python3 hd.py chN 番号,.. 出力 [位置,..]   /  python3 hd.py comp 絵,.. 出力 [コマ,..]
 W,H,X,Y は720pの単位のまま。絵の配列だけを1.5倍にし、ぼかし、線、文字、変形は、ここで1.5倍に直す"""
import sys,os,re,types,importlib.abc,importlib.util,numpy as np,cv2 as C
os.environ['RD']='r1080/' if not os.environ.get('LOWR') else 'r/'
K=1.5;W,H,WW,HH=1280,720,1920,1080;OFF=(K-1)/2;F=np.float32
SCR={(HH,WW),(HH,WW*2),(HH*2,WW),(HH*2,WW*2)}
def scr(a): return getattr(a,'ndim',0)>=2 and a.shape[:2] in SCR
AF=np.array([[K,0,OFF],[0,K,OFF],[0,0,1.]]);AI=np.linalg.inv(AF)
def IP(x): return int(round(float(x)*K))
def AR(n): return (np.arange(round(n*K),dtype=F)+F(.5))/F(K)-F(.5)
def AM(a): return float((np.argmin(a)+.5)/K-.5)
class CV:
    def __getattr__(s,n): return getattr(C,n)
    def GaussianBlur(s,a,ks,sx=0,sigmaX=None,sigmaY=0,**k):
        q=K if scr(a) else 1;sx=sx if sigmaX is None else sigmaX;return C.GaussianBlur(a,ks,sigmaX=sx*q,sigmaY=sigmaY*q,**k)
    def blur(s,a,ks,**k): return C.blur(a,tuple(q if q==1 or not scr(a) else round(q*K)|1 for q in ks),**k)
    def dilate(s,a,ke,**k): 
        if scr(a): n=round(max(ke.shape)*K)|1;ke=np.ones((n,n),np.uint8)
        return C.dilate(a,ke,**k)
    def remap(s,src,mx,my,*a,**k):
        if scr(src): mx,my=[(q*F(K)+F(OFF)).astype(F) for q in(mx,my)]
        return C.remap(src,mx.astype(F),my.astype(F),*a,**k)
    def _m(s,src,M,ds):
        M=np.asarray(M,float);M=M if M.shape[0]==3 else np.r_[M,[[0,0,1]]]
        if tuple(ds)==(WW,HH): M=AF@M
        if scr(src): M=M@AI
        return M
    def warpAffine(s,src,M,ds,**k): return C.warpAffine(src,s._m(src,M,ds)[:2],ds,**k)
    def warpPerspective(s,src,M,ds,**k): return C.warpPerspective(src,s._m(src,M,ds),ds,**k)
    def Laplacian(s,a,d,**k): return C.Laplacian(a,d,**k)*(K if scr(a) else 1)
    def Canny(s,a,l,h,**k): return C.Canny(a,l/1.35,h/1.35,**k) if scr(a) else C.Canny(a,l,h,**k)
    def minMaxLoc(s,a):
        r=C.minMaxLoc(a);return (r[0],r[1],*[tuple((q+.5)/K-.5 for q in p) for p in r[2:]]) if scr(a) else r
    def _p(s,p,sh): return tuple(int(round((float(q)/2**sh*K+OFF)*16)) for q in p)
    def _t(s,t): return t if t<0 else max(1,round(t*K))
    def line(s,im,a,b,c,t=1,lt=8,sh=0): return C.line(im,s._p(a,sh),s._p(b,sh),c,s._t(t),lt,4) if scr(im) else C.line(im,a,b,c,t,lt,sh)
    def circle(s,im,a,r,c,t=1,lt=8,sh=0): return C.circle(im,s._p(a,sh),int(round(r/2**sh*K*16)),c,s._t(t),lt,4) if scr(im) else C.circle(im,a,r,c,t,lt,sh)
    def ellipse(s,im,a,ax,an,s0,s1,c,t=1,lt=8,sh=0): return C.ellipse(im,s._p(a,sh),tuple(int(round(q/2**sh*K*16)) for q in ax),an,s0,s1,c,s._t(t),lt,4) if scr(im) else C.ellipse(im,a,ax,an,s0,s1,c,t,lt,sh)
    def _q(s,ps,sh): return [np.int32(np.round((np.asarray(p,float)/2**sh*K+OFF)*16)) for p in ps]
    def fillPoly(s,im,ps,c,lt=8,sh=0): return C.fillPoly(im,s._q(ps,sh),c,lt,4) if scr(im) else C.fillPoly(im,ps,c,lt,sh)
    def polylines(s,im,ps,cl,c,t=1,lt=8,sh=0): return C.polylines(im,s._q(ps,sh),cl,c,s._t(t),lt,4) if scr(im) else C.polylines(im,ps,cl,c,t,lt,sh)
class NP:
    def __getattr__(s,n): return getattr(np,n)
    def roll(s,a,sh,ax=None):
        if scr(a): sh=tuple(IP(q) for q in sh) if isinstance(sh,tuple) else IP(sh)
        return np.roll(a,sh,ax)
def paren(s,i):
    """s[i]=='(' の閉じ位置"""
    d=0
    for j in range(i,len(s)):
        d+=(s[j]=='(')-(s[j]==')')
        if d==0: return j
def tr(s,name):
    s=s.replace('import sys,os,glob,cv2,numpy as np','import sys,os,glob').replace('import json,sys,os,cv2,numpy as np','import json,sys,os').replace('import cv2,numpy as np\n','\n')
    s=s.replace('np.meshgrid(np.arange(W,dtype=F),np.arange(H,dtype=F))','np.meshgrid(AR(W),AR(H))')
    for a,b in((r'\(H,W\)','(HH,WW)'),(r'\(H,W,3\)','(HH,WW,3)'),(r'\(W,H\)','(WW,HH)')): s=re.sub(a,b,s)
    # 横に流す雲や霧の切り出し
    i=0
    while 1:
        m=re.compile(r'\[:,int\(').search(s,i)
        if not m: break
        a=m.end()-1;b=paren(s,a);e=s[a+1:b];t=f':int({e})+W]'
        if s[b+1:b+1+len(t)]==t: s=s[:m.start()]+f'[:,IP({e}):IP({e})+WW]'+s[b+1+len(t):]
        i=m.start()+6
    s=s.replace('[:,:W]','[:,:WW]').replace('[int(H*.47):,int(W*.355):int(W*.755)]','[IP(H*.47):,IP(W*.355):IP(W*.755)]')
    s=re.sub(r"'r/([a-z0-9]+_\*\.exr)'",r"R+'\1'",s)
    # fbm(種,x,y,W..,H..)
    out='';i=0
    for m in re.finditer(r'(?<![A-Za-z_])fbm\(',s):
        if m.start()<i: continue
        b=paren(s,m.end()-1);q=s[m.end():b];out+=s[i:m.end()]+(q if 'def ' in s[max(0,m.start()-5):m.start()] else re.sub(r'\bW\b','WW',re.sub(r'\bH\b','HH',q)))+')';i=b+1
    s=out+s[i:];s=s.replace('w=W,h=H','w=WW,h=HH')
    s=s.replace('float(np.argmin(','(AM(').replace('int(np.argmin(','int(AM(').replace('w=np.argmin(np.abs(x[0]','w=AM(np.abs(x[0]').replace('h=np.argmin(np.abs(y[:,0]','h=AM(np.abs(y[:,0]')
    if name=='comp':
        a=s.index('class Still:');b=s.index('def flames(');s=s[:a]+s[a:b].replace('cv2.','cv0.').replace('X-p[','PX-p[').replace('Y-p[','PY-p[').replace('X-q[','PX-q[').replace('Y-q[','PY-q[').replace('(0,0),2.2)','(0,0),3.3)').replace('(0,0),.8)','(0,0),1.2)').replace('(5,5)','(7,7)')+s[b:]
        s=s.replace('def bl(f,s,q=4): return cv2.resize(cv2.GaussianBlur(cv2.resize(f,(f.shape[1]//q,f.shape[0]//q),interpolation=cv2.INTER_AREA),(0,0),s/q),(f.shape[1],f.shape[0]))','def bl(f,s,q=4): return cv0.resize(cv0.GaussianBlur(cv0.resize(f,(f.shape[1]//q,f.shape[0]//q),interpolation=cv0.INTER_AREA),(0,0),s*KP/q),(f.shape[1],f.shape[0]))')
        s=s.replace('h,w=int(T.shape[0]*scale),int(T.shape[1]*scale);','scale=scale*KP;x0,y0=IP(x0),IP(y0);h,w=int(T.shape[0]*scale),int(T.shape[1]*scale);').replace('min(W,x0+w),min(H,y0+h);S=cv2.GaussianBlur(S,(0,0),5)','min(WW,x0+w),min(HH,y0+h);S=cv0.GaussianBlur(S,(0,0),7.5)')
        s=s.replace('.text((x*W,y*H),t,255,font=font(s)','.text((x*WW,y*HH),t,255,font=font(round(s*KP))').replace('.text((W-28,H-22),t,255,font=font(34)','.text((WW-42,HH-33),t,255,font=font(51)')
        s=s.replace('I[:,:dx]=I[:,dx:dx+1] if dx else 0','I[:,:IP(dx)]=I[:,IP(dx):IP(dx)+1] if dx else 0').replace('hh=ww*H/W','hh=ww*H/W')
        s=s.replace("rdm(f\"r/{","rdm(f\"{R}{")
    if name=='comp': s=s.replace('import edl\n','import edl\ncv2,np=CV_,NP_\n',1)
    if os.path.exists('o/hd/fire_ch2.mp4'): s=s.replace('o/fire_ch2.mp4','o/hd/fire_ch2.mp4')
    if name=='big': s=s.replace('from comp import bl,grade,W,H,Emb','from comp import *;cv2,np=CV_,NP_')
    if name=='film': s=s.replace('h,w=m.shape;return','h,w=m.shape;h,w=h/KP,w/KP;return')
    if name=='ch3': s=s.replace('(H//18+1,W//18+1)','(H//18+1,W//18+1)')
    if name=='ch7': s=s.replace('castle_ink(W,H,','castle_ink(WW,HH,').replace('_z=(y[1,0]-y[0,0])','_z=(y[1,0]-y[0,0])*KP')
    return s
PX,PY=np.meshgrid(np.arange(WW,dtype=F),np.arange(HH,dtype=F))
ENV=dict(CV_=CV(),NP_=NP(),cv2=CV(),cv0=C,np=NP(),IP=IP,AR=AR,AM=AM,KP=K,WW=WW,HH=HH,PX=PX,PY=PY)
NAMES={'comp','film','big'}|{f'ch{i}' for i in range(1,8)}
class L_(importlib.abc.Loader):
    def __init__(s,n): s.n=n
    def create_module(s,sp): return None
    def exec_module(s,m): p=s.n+'.py';m.__file__=p;m.__dict__.update(ENV);exec(compile(tr(open(p).read(),s.n),p,'exec'),m.__dict__)
class M_(importlib.abc.MetaPathFinder):
    def find_spec(s,n,path=None,target=None):
        if n in NAMES: return importlib.util.spec_from_loader(n,L_(n))
sys.path.insert(0,os.getcwd());sys.meta_path.insert(0,M_())
import sheet;_r=sheet.rdm
def rdm(p):
    a,d=_r(p)
    if a.shape[1]==1280: 
        if os.environ.get('STRICT'): raise FileNotFoundError('720p '+p)
        a=C.resize(a,(WW,HH),interpolation=C.INTER_CUBIC);d=None if d is None else C.resize(d,(WW,HH),interpolation=C.INTER_NEAREST)
    return a,d
sheet.rdm=rdm
if __name__=='__main__':
    n=sys.argv[1];sys.argv=[n+'.py']+sys.argv[2:]
    if n=='comp':
        s=tr(open('comp.py').read(),'comp');g={'__name__':'__main__','__file__':'comp.py',**ENV};exec(compile(s,'comp.py','exec'),g)
    else:
        m=importlib.import_module(n);import film;film.main(m.P,m.draw,m.END)
