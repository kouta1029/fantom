"""1280x720の座標で書かれた合成の台本を、そのまま1920x1080で動かすための層。
 絵の配列だけを1.5倍にし、線、文字、ぼかし、変形の座標は、ここで1.5倍に直す"""
import sys,os,re,math,types,functools,numpy as np,cv2 as C,OpenEXR as OX
K=1.5; W,H=1280,720; WW,HH=1920,1080; OFF=(K-1)/2
SCR={WW*4,WW*2,WW,WW//2,WW//4,WW//3,WW//6,WW//8,2112,1056,528}
def scr(a): return getattr(a,'ndim',0)>=2 and a.shape[1] in SCR
AF=np.array([[K,0,OFF],[0,K,OFF],[0,0,1.]]); AI=np.linalg.inv(AF)
class G(np.ndarray):
    """もとの大きさの文字と、1.5倍で描いた文字(hr)の組"""
    def __array_finalize__(s,o): s.hr=None
    def __array_ufunc__(s,uf,me,*a,**k):
        o=k.pop('out',None); k2=dict(k)
        r=getattr(uf,me)(*[np.asarray(x) if isinstance(x,G) else x for x in a],**k)
        if o: o[0][...]=r; return o[0]
        if me=='__call__' and isinstance(r,np.ndarray) and all(isinstance(x,G) and x.hr is not None or np.ndim(x)==0 for x in a): return mk(r,getattr(uf,me)(*[x.hr if isinstance(x,G) else x for x in a],**k2))
        return r
    def __array_function__(s,f,ty,a,k):
        b=[np.asarray(x) if isinstance(x,G) else x for x in a]; r=f(*b,**k)
        if isinstance(a[0],G) and a[0].hr is not None:
            if f is np.pad and np.ndim(a[1])==0: return mk(r,np.pad(a[0].hr,round(a[1]*K),**k))
            if f is np.clip: return mk(r,np.clip(a[0].hr,*b[1:],**k))
        return r
def mk(m,hr): m=np.asarray(m).view(G); m.hr=np.asarray(hr); return m
def up(m): return m.hr if isinstance(m,G) and m.hr is not None else C.resize(np.asarray(m),None,fx=K,fy=K,interpolation=C.INTER_CUBIC)
raw=lambda a:np.asarray(a) if isinstance(a,G) else a
class CV:
    def __getattr__(s,n): return getattr(C,n)
    def warpAffine(s,src,M,ds,**k):
        if tuple(ds)!=(WW,HH):
            return C.warpAffine(raw(src),M,ds,**k)
        A=AF@np.r_[np.asarray(M,float)[:2],[[0,0,1]]]
        if isinstance(src,G) and src.hr is not None: src=src.hr; A=A@AI
        elif scr(src): A=A@AI
        f=k.get('flags',C.INTER_LINEAR)
        return C.warpAffine(raw(src),A[:2].astype(np.float64),(WW,HH),**{**k,'flags':f})
    def GaussianBlur(s,a,ks,sx=0,sigmaX=None,sigmaY=0,**k):
        q=K if scr(a) else 1; sx=sx if sigmaX is None else sigmaX
        r=C.GaussianBlur(raw(a),ks,sigmaX=sx*q,sigmaY=sigmaY*q,**k)
        return mk(r,C.GaussianBlur(a.hr,ks,sigmaX=sx*K,sigmaY=sigmaY*K,**k)) if isinstance(a,G) and a.hr is not None else r
    def _k(s,a,ke):
        if not scr(a): return ke
        n=max(ke.shape); m=round(n*K); m+=(m%2==0 and n%2==1); return np.ones((m,m),np.uint8)
    def dilate(s,a,ke,**k): return C.dilate(raw(a),s._k(a,ke),**k)
    def erode(s,a,ke,**k): return C.erode(raw(a),s._k(a,ke),**k)
    def medianBlur(s,a,n): return C.medianBlur(raw(a),{3:5,5:7 if a.dtype==np.uint8 else 5}.get(n,n) if scr(a) else n)
    def Sobel(s,a,d,x,y,**k): r=C.Sobel(raw(a),d,x,y,**k); return r*K if scr(a) else r
    def remap(s,src,mx,my,*a,**k):
        if scr(src) and src.shape[0]*WW==src.shape[1]*HH: mx,my=[(q*K+OFF).astype(np.float32) for q in(mx,my)]
        return C.remap(raw(src),mx,my,*a,**k)
    def _p(s,p,sh): return np.int32(np.round((np.asarray(p,float)/2**sh*K+OFF)*16))
    def _t(s,t): return t if t<0 else max(1,round(t*K))
    def line(s,im,a,b,c,t=1,lt=8,sh=0,**k):
        t=k.get('thickness',t); lt=k.get('lineType',lt); sh=k.get('shift',sh)
        return C.line(im,tuple(map(int,s._p(a,sh))),tuple(map(int,s._p(b,sh))),c,s._t(t),lt,4) if scr(im) else C.line(im,a,b,c,t,lt,sh)
    def circle(s,im,a,r,c,t=1,lt=8,sh=0,**k):
        t=k.get('thickness',t); lt=k.get('lineType',lt); sh=k.get('shift',sh)
        return C.circle(im,tuple(map(int,s._p(a,sh))),int(round(r/2**sh*K*16)),c,s._t(t),lt,4) if scr(im) else C.circle(im,a,r,c,t,lt,sh)
    def ellipse(s,im,a,ax,an,s0,s1,c,t=1,lt=8,sh=0):
        return C.ellipse(im,tuple(map(int,s._p(a,sh))),tuple(int(round(q/2**sh*K*16)) for q in ax),an,s0,s1,c,s._t(t),lt,4) if scr(im) else C.ellipse(im,a,ax,an,s0,s1,c,t,lt,sh)
    def rectangle(s,im,a,b,c,t=1,lt=8,sh=0):
        return C.rectangle(im,tuple(int(round(q*K)) for q in a),tuple(int(round(q*K+K-1)) for q in b),c,s._t(t),lt,0) if scr(im) else C.rectangle(im,a,b,c,t,lt,sh)
    def polylines(s,im,ps,cl,c,t=1,lt=8,sh=0): return C.polylines(im,[s._p(p,sh) for p in ps],cl,c,s._t(t),lt,4) if scr(im) else C.polylines(im,ps,cl,c,t,lt,sh)
    def fillPoly(s,im,ps,c,lt=8,sh=0): return C.fillPoly(im,[s._p(p,sh) for p in ps],c,lt,4) if scr(im) else C.fillPoly(im,ps,c,lt,sh)
    def resize(s,a,ds,**k): return C.resize(raw(a),ds,**k)
    def imread(s,p,*a):
        q=hdp(p); im=C.imread(q if os.path.exists(q) else p,*a)
        if im is None: raise FileNotFoundError(p)
        if im.shape[1]==1280 and os.environ.get('NOLOW'): raise FileNotFoundError(q)
        if im.shape[1]==1280: LOWS.add(p); im=C.resize(im,(WW,HH),interpolation=C.INTER_CUBIC)
        return im
LOWS=set()
def hdp(p):
    d=os.path.realpath(os.path.dirname(os.path.join(os.getcwd(),p))); return re.sub(r'^/root/(iz\d*)/',r'/root/hd/\1/',d+'/')+os.path.basename(p)
OF=OX.File
class _Q: pass
def File(p,*a,**k):
    q=hdp(p)
    if os.path.exists(q): return OF(q,*a,**k)
    e=OF(p); o=_Q(); pt=_Q(); ch={}
    for x in e.parts:
        for n,c in x.channels.items():
            v=c.pixels
            if v.shape[1] in(1280,1600):
                if os.environ.get('NOLOW'): raise FileNotFoundError(q)
                v=C.resize(v.astype(np.float32),None,fx=K,fy=K,interpolation=C.INTER_NEAREST if 'Z' in n.split('.')[-1] or 'epth' in n else C.INTER_LINEAR)
            t=_Q(); t.pixels=v; ch[n]=t
    LOWS.add(p); pt.channels=ch; o.parts=[pt]; o.channels=lambda *a:ch; return o
OX.File=File
def AR(n): return ((np.arange(round(n*K),dtype=np.float32)+.5)/K-.5)
def LOW(g): return C.resize(np.asarray(g,np.float32),(W,H),interpolation=C.INTER_AREA)
cv=CV()
def IP(x): return int(round(x*K))
def tr(s):
    """絵の大きさを表している所だけを1080pに"""
    s=re.sub(r'np\.mgrid\[0:H,0:W\]\.astype\(np\.float32\)','np.stack(np.meshgrid(AR(H),AR(W),indexing="ij"))',s)
    s=re.sub(r'np\.mgrid\[0:SH_,0:W\]\.astype\(np\.float32\)','np.stack(np.meshgrid(AR(SH_),AR(W),indexing="ij"))',s)
    for a,b in((r'\(H,W\b','(HH,WW'),(r'\(W,H\)','(WW,HH)'),(r'\(W//','(WW//'),(r',H//(\d)\)',r',HH//\1)'),(r'\(H\*(\w+),W\*(\w+)',r'(HH*\1,WW*\2'),(r'\(SH_,W\b','(IP(SH_),WW'),(r'\(W,SH_\)','(WW,IP(SH_))'),(r'(LK\.noise\(\w+),H,W',r'\1,HH,WW'),(r'np\.arange\((W|H),dtype=np\.float32\)',r'AR(\1)'),(r'np\.arange\((W|H)\)',r'AR(\1)'),(r'repeat\(H,0\)','repeat(HH,0)'),(r'repeat\(W,1\)','repeat(WW,1)'),
      (r'np\.median\(g\[','np.median(LOW(g)['),(r'a\.shape\[1\]<=1280','a.shape[1]<=WW'),(r'\(1408,792\)','(2112,1188)')): s=re.sub(a,b,s)
    return s
D_=dict(_sa=lambda m:_sa(m),KP=K,WW=WW,HH=HH,AR=AR,LOW=LOW,IP=IP)
def drawmod():
    """線と文字の道具を、1080pのものに"""
    import text; L0=text.line
    def line(tx,size,w=600,sp=.0): return mk(L0(tx,size,w,sp),L0(tx,size*K,w,sp))
    s=tr(open('/root/iz3/draw.py').read()).replace('import math,numpy as np,cv2','import math,numpy as np').replace('from text import line','')
    m=types.ModuleType('draw'); m.__dict__.update(D_,cv2=cv,line=line); exec(compile(s,'draw','exec'),m.__dict__); d=m.__dict__
    def stamp(im,m,x,y,col,a):
        m=up(m); X,Y=x*K,y*K; h,w=m.shape; xi,yi=int(np.floor(X)),int(np.floor(Y)); m=C.warpAffine(m,np.float32([[1,0,X-xi],[0,1,Y-yi]]),(w+1,h+1)); h,w=m.shape; x0,y0=max(0,xi),max(0,yi); x1,y1=min(WW,xi+w),min(HH,yi+h)
        if x1<=x0 or y1<=y0: return
        s=(m[y0-yi:y1-yi,x0-xi:x1-xi]*a)[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-s)+col*s
    def lines(ps,w=1.4,scale=2):
        m=np.zeros((HH*scale,WW*scale),np.uint8)
        for p in ps: C.polylines(m,[np.int32(np.round((np.asarray(p,float)*K+OFF)*scale*16))],False,255,max(1,round(w*K*scale)),C.LINE_AA,4)
        return C.resize(m,(WW,HH),interpolation=C.INTER_AREA).astype(np.float32)/255
    def shad(im,m,a=.45): blend(im,np.clip(C.resize(C.GaussianBlur(C.resize(m,(WW//2,HH//2)),(0,0),3.3),(WW,HH))*1.6,0,1)*a,d['BLK'])
    d.update(stamp=stamp,lines=lines,shad=shad,blend=blend); return m
def _sa(m):
    '''空との境目を、なめらかに'''
    m=m.astype(np.float32); return m if m.min()==1 else C.GaussianBlur(m,(0,0),.75)
def fillsky(I,a):
    '''背景なしで描いた絵の境目から、黒いふちを取る。物の色を、外へ数画素だけ広げておく'''
    if a.min()>.999: return I
    m=(a>.02).astype(np.float32); J=np.where(m[...,None]>0,I/np.maximum(a,.02)[...,None],0).astype(np.float32); near=(a>.6).astype(np.float32); o=J*(a>.6)[...,None]
    n=np.zeros_like(J); w=np.zeros_like(m)
    for s in(1.,2.5): b=C.GaussianBlur(o,(0,0),s); g=C.GaussianBlur(near,(0,0),s); k=(w<1e-3)&(g>1e-3); n[k]=b[k]/g[k][:,None]; w[k]=1
    return np.where((a>.6)[...,None],J,np.where((w>0)[...,None],n,J)).astype(np.float32)
def _box(m):
    r=np.flatnonzero(m.any(1))
    if not len(r): return None
    y0,y1=r[0],r[-1]+1; c=np.flatnonzero(m[y0:y1].any(0)); return y0,y1,c[0],c[-1]+1
def blend(im,m,col):
    if m.shape!=im.shape[:2]: m=m[...,None]; im[:]=im*(1-m)+col*m; return
    b=_box(m)
    if b is None: return
    s=np.s_[b[0]:b[1],b[2]:b[3]]; q=m[s][...,None]; im[s]=im[s]*(1-q)+(col if np.ndim(col)<2 else np.broadcast_to(col,im.shape)[s])*q
def fillp(im,p,col,a):
    p=np.int32(np.round((np.int32(np.asarray(p)*16)/16*K+OFF)*16)); x0,y0=np.maximum(p.min(0)//16-3,0); x1,y1=np.minimum(p.max(0)//16+4,(WW,HH))
    if x1<=x0 or y1<=y0: return
    m=np.zeros((y1-y0,x1-x0),np.uint8); C.fillPoly(m,[p-np.int32([x0*16,y0*16])],255,C.LINE_AA,4); m=m[...,None].astype(np.float32)/255*a; s=np.s_[y0:y1,x0:x1]; im[s]=im[s]*(1-m)+np.array(col,np.float32)*m
_fm=types.ModuleType('film')
@functools.lru_cache(8)
def _vr(h,w): yy,xx=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2)*.75); return np.clip(r-.35,0,1).astype(np.float32)**1.6
_M=np.array([[.856,.0951,.0483],[.1373,.7612,.1014],[.1112,.0768,.8113]],np.float32); _MI=np.linalg.inv(_M).astype(np.float32)
def film(a,seed=0,exp=.15,bloom=.16,con=1.10,sat=1.12,grain=.016,vig=.30):
    """iz3/film.py と同じ計算を、速い順序で"""
    h,w=a.shape[:2]; k=w/1920; a=np.nan_to_num(np.asarray(a,np.float32)); a*=np.float32(2**exp); q=C.resize(a,(w//4,h//4),interpolation=C.INTER_AREA); br=np.clip(q-.62,0,8); b=sum(C.GaussianBlur(br,(0,0),s*k/4)*g for s,g in((14,.45),(48,.33),(130,.22))); b=C.resize(b,(w,h)); b*=(np.array([1.,.86,.68])*bloom*2.2).astype(np.float32); a+=b
    x=C.transform(a,_M); np.maximum(x,1e-10,out=x); C.log(x,x); x*=np.float32(1/math.log(2)); np.clip(x,-12.47393,4.026069,out=x); x+=np.float32(12.47393); x/=np.float32(16.5)
    y=np.full_like(x,15.5)
    for c in(-40.14,31.96,-6.868,.4298,.1191,-.00232): y*=x; y+=np.float32(c)
    y=C.transform(y,_MI); np.clip(y,0,1,out=y); l=C.transform(y,np.array([[.2126,.7152,.0722]],np.float32)); l=l.reshape(h,w,1); y-=l; y*=np.float32(sat*1.18); y+=l; y-=np.float32(.5); y*=np.float32(con); y+=np.float32(.5); np.clip(y,0,1,out=y)
    y+=(1-l)*(l>0)*np.array([-.012,.003,.012],np.float32); y*=(1-np.float32(vig)*_vr(h,w))[...,None]
    g=np.random.default_rng(seed).normal(0,1,(h,w)).astype(np.float32); g=C.GaussianBlur(g,(0,0),max(.5,.7*k)); g*=np.float32(grain)/g.std(); g*=1-np.float32(.55)*l[...,0]; y+=g[...,None]
    np.clip(y,0,1,out=y); y*=255; y+=.5; return y.astype(np.uint8)
_fm.film=film; sys.modules['film']=_fm
def crop(im,z,cx,cy): h,w=im.shape[:2]; s=WW/w*z; return C.warpAffine(im,np.float32([[s,0,WW/2-s*cx*w],[0,s,HH/2-s*cy*h]]),(WW,HH),flags=C.INTER_AREA if s<1 else C.INTER_CUBIC,borderMode=C.BORDER_REFLECT)
FIX=[]
def load(d,fix=()):
    """izNの合成の台本を、1080pで読みこむ"""
    N=int(d[2:]); os.chdir('/root/'+d); p=f'comp{N}.py'; s=open(p).read()
    for a,b in fix:
        if a in s: s=s.replace(a,b)
    s=tr(s).replace("open('warp.py').read()","open('warp.py').read().replace('W,H=1280,720','W,H=1920,1080; WW,HH=W,H')")
    sys.path[:0]=['/root/'+d,'/root/iz5','/root/iz3']; sys.modules['draw']=drawmod()
    j=s.index("if __name__=='__main__'"); m=types.ModuleType('comp'); m.__file__=p; m.__dict__.update(D_); s=s[:j]
    k=s.index('GF={'); s=s[:k]+'crop=_crop\n'+('fillp=_fillp\n' if 'def fillp(' in s else '')+s[k:]; m.__dict__.update(_crop=crop,_fillp=fillp)
    m.__dict__['cv2']=cv; sys.modules['comp']=m; exec(compile(s,p,'exec'),m.__dict__)
    wp=m.__dict__['wp']; l0=wp.load
    def load(f):
        I,Z=l0(f); e=File(f'k/{f}.exr'); d={n:q.pixels for x in e.parts for n,q in x.channels.items()}; v=next(v for k,v in d.items() if k.endswith('Combined')); return (fillsky(I,v[...,3].astype(np.float32)) if v.shape[-1]==4 else I),Z
    wp.load=load
    if 'cedar2d' in m.__dict__:      # 粒の位置は、もとの大きさで決める
        o=open(p).read(); j=o.index('def cedar2d'); q=o[j:o.index('\ndef ',j+5)]; big=[]
        class R_:
            def __getattr__(s,n): return getattr(C,n)
            def resize(s,a,ds,**k): big.append(a); return C.resize(a,ds,**k)
        g=dict(np=np,cv2=R_(),W=W,H=H,math=math); exec(q,g); f=g['cedar2d']
        @functools.lru_cache(None)
        def cedar2d(): r=f(); return (C.resize(big[0],(WW,HH),interpolation=C.INTER_AREA).astype(np.float32)/255,)+r[1:]
        m.cedar2d=cedar2d
    return m

WF=("W,H=1280,720","W,H=1920,1080")
def load_old(d):
    """冒頭(iz)、境内(iz1)、発掘(iz2)の合成の台本を、1080pで読みこむ"""
    os.chdir('/root/'+d); sys.path[:0]=['/root/'+d]; dm=drawmod(); m=types.ModuleType('comp'); g=m.__dict__; g.update(D_,cv2=cv,cvraw=C)
    p={'iz':'comp.py','iz1':'comp1.py','iz2':'comp2.py'}[d]; m.__file__=p; s=open(p).read(); s=s[:s.index("if __name__=='__main__'")]
    if d=='iz2': sys.modules['draw']=dm
    else: s=re.sub(r'(import [^\n]*?),cv2',r'\1',s).replace('from text import line',''); g['line']=dm.line
    if d=='iz1':
        a=s.index('rng=np.random.default_rng(3)'); b=s.index('def down(a)'); c=s.index('def ghost'); e=s.index('# --- 1-4 の図 ---')
        s=s[:a]+s[a:b].replace('cv2.','cvraw.')+s[b:c]+s[c:e].replace('cv2.','cvraw.')+s[e:]
        q="# --- 墨の神殿 ---"; s=s.replace(q,"stamp,lines,shad=_dm.stamp,_dm.lines,_dm.shad\n"+q)
    if d=='iz':
        w=types.ModuleType('warp'); exec(open('warp.py').read().replace(*WF),w.__dict__); sys.modules['warp']=w; q="def seg("; s=s.replace(q,"stamp=_dm.stamp\n"+q)
    g['_dm']=dm; s=tr(s).replace("open('warp.py').read()","open('warp.py').read().replace('W,H=1280,720','W,H=1920,1080')"); exec(compile(s,p,'exec'),g)
    if d=='iz':
        import json; from film import film; w=sys.modules['warp']; ca={}; st={}
        def KFi(f):
            if f not in ca:
                for k in [k for k in ca if k<f-8]: del ca[k]
                ca[f]=w.load(f)
            return ca[f]
        KK=w.keys()
        def frame(n):
            t=n/24; ss=g['ss']
            if n<698:
                a=max(k for k in KK if k<=n)
                im=KFi(n)[0] if a==n else (lambda b:w.between(n,a,b,*KFi(a),*KFi(b)))(min(k for k in KK if k>n))
                im=g['caption'](film(im,n),ss(23.,23.6,t)*(1-ss(28.2,28.7,t)) if n>=528 else 0); return (im*ss(-.1,1.3,t)).astype(np.uint8) if t<1.3 else im
            if not st: z=np.load('art.npz'); st.update(last=w.load(697)[0],art=(z['ink'],z['wash']),P=json.load(open('ink.json')))
            return g['part3'](n,st['last'],st['art'],st['P'])
        m.frame=frame
    return m
