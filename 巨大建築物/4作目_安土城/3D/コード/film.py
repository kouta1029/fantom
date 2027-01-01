"""本編の共通部品。章ごとの CUTS から、コマの長さと声の位置を決める。
CUTS: (番号, 声の前の秒, 声の後の秒, [(文字, 出る割合0-1, 大きさ, x, y)], 右下の札)"""
import json,sys,os,cv2,numpy as np
from comp import *
import comp
J={x['番号']:x['秒数'] for x in json.load(open('v/hon/声.json'))['文']}
def plan(CUTS,silent={},tight=False):
    """tight: ふつうの間だけを少し詰める（章の頭と、わざと長くとった間は変えない）"""
    f=0;P=[]
    for c in CUTS:
        n,a,b,tx,lb=c
        if tight: a=a*.75 if a<.6 else a;b=b*.55 if b<1. else b
        d=J.get(n,silent.get(n,0));m=int(round((a+d+b)*24));P.append(dict(id=n,f0=f,n=m,v=(f/24+a) if n in J else None,d=d,lb=lb,tx=[(t,int((a+d*q)*24),s,x,y) for t,q,s,x,y in tx]));f+=m
    return P,f
def label(I,t,s,x,y,u,left,col=(1,.975,.93)):
    """本編の文字。予告編より静かに出す（跳ねない）"""
    a=min(1,(u+1)/9)*min(1,max(0,left)/7);a=a*a*(3-2*a)
    if a<=0: return I
    m=np.zeros((H,W),F)
    for i,l in enumerate(t.split('｜')): m=np.maximum(m,textlayer(l,s if i==0 else int(s*.62),x,y+(i*s*1.12)/H))
    sh=np.clip(bl(m,18,2)*1.5+cv2.GaussianBlur(m,(0,0),4)*.6,0,1)*.70;I=I*(1-sh[...,None]*a);m=m[...,None]*a;return I*(1-m)+np.array(col,F)*m
def go(P,draw,out,ks=None,test=None):
    os.makedirs(out,exist_ok=True)
    for p in P:
        if ks and p['id'] not in ks: continue
        st=[int(x*(p['n']-1)) for x in test] if test else None
        hit=[]
        if st:   # 確かめのときは、要るコマだけ計算する
            import builtins;m_=sys.modules[draw.__module__];q_=sorted(set(st));m_.range=lambda *a,N_=p['n']:(hit.append(1) or q_) if a==(N_,) and not hit else builtins.range(*a)
        for f,I in enumerate(draw(p['id'],p['n'])):
            if hit: f=q_[f] if f<len(q_) else 10**9
            if f>=p['n'] or (st and f>max(st)): break
            if st and f not in st: continue
            for t,a,s,x,y in p['tx']:
                if f>=a: I=label(I,t,s,x,y,f-a,p['n']-1-f)
            if p['lb']: q=ease((f-p.get('ld',0))/12);I=small(I,p['lb'],.75*q) if q>0 else I
            cv2.imwrite(f"{out}/{p['f0']+f:05d}.jpg",(np.clip(I,0,1)*255).astype(np.uint8)[...,::-1],[1,95])
def main(P,draw,n):
    """python3 chN.py 番号,..|all 出力 [0〜1の位置,..]"""
    a=sys.argv
    if len(a)<2: print(n,round(n/24,2));[print(p['id'],round(p['f0']/24,2),p['n']) for p in P];return
    go(P,draw,a[2],None if a[1]=='all' else a[1].split(','),[float(x) for x in a[3].split(',')] if len(a)>3 else None)
def ease(u):
    u=np.clip(u,0,1);u=u*u*(3-2*u);return u if isinstance(u,np.ndarray) and u.ndim else float(u)
class Any_:
    """動く絵があれば間を埋めて使い、1枚しかなければ奥行きのある止め絵として使う。 S(f,N,時間の倍率)"""
    def __init__(s,k,st=4,z=(1.,1.08),pan=(0,0),par=.4,crop=(.5,.5,1.),last=None):
        L=sorted(glob.glob(f'{comp.R}{k}_*.exr'));s.mv=len(L)>2
        if s.mv: s.q=Seq(k,int(L[1][-7:-4])-int(L[0][-7:-4]));s.last=int(L[-1][-7:-4]);s.z=z
        else: s.q=Still(k,z,pan,par,crop)
    def __call__(s,f,N,sp=1.,off=0,push=0.):
        if s.mv:
            g=float(min(s.last,max(0,(f-off)*sp)));I=s.q(g);s.D=s.q.D
            if push: z=1.+push*f/N;I=cv2.remap(I,(X-W/2)/z+W/2,(Y-H/2)/z+H/2,cv2.INTER_CUBIC);s.D=cv2.remap(s.D,(X-W/2)/z+W/2,(Y-H/2)/z+H/2,0)
            return I
        I=s.q(f/N);s.D=s.q.D;return I
def bob(I,f,rate=.262,a=5.,b=3.):
    """歩く人の目線の揺れ"""
    dy=a*abs(np.sin(f*rate))-a*.6;dx=b*np.sin(f*rate);z=1.03;return cv2.remap(I,((X-W/2)/z+W/2+dx).astype(F),((Y-H/2)/z+H/2+dy).astype(F),1,borderMode=cv2.BORDER_REFLECT)
def shim(I,f,y0,y1,a=3.):
    """水面のゆれ。y0からy1で強くなる"""
    w=np.clip((Y-y0)/(y1-y0),0,1);return cv2.remap(I,(X+w*a*np.sin(Y*.13+f*.17+X*.01)).astype(F),(Y+w*a*.5*np.sin(X*.045+f*.2)).astype(F),1,borderMode=cv2.BORDER_REFLECT)
def G(cx,cy,sx,sy): return np.exp(-(((X-W*cx)/sx)**2+((Y-H*cy)/sy)**2))[...,None]
def drift(m,f,vx,vy=0.): h,w=m.shape;q=lambda v,n:(n-1)-np.abs(v%(2*(n-1))-(n-1));return cv2.remap(m,q(X+f*vx,w).astype(F),q(Y+f*vy,h).astype(F),1)
def smoke(I,f,m,x,y,w=60,h=420,col=(.5,.5,.52),k=.6,sway=40,bright=None):
    """細い煙。x,y=根もと(画素)"""
    q=np.clip((y-Y)/h,0,1.);c=x+sway*np.sin(q*4.2-f*.045)*q+sway*.6*q*q;ww=w*(.12+.9*q);n=drift(m,f,.4,3.2);a=np.exp(-((X-c)/ww)**2)*(Y<y)*(1-q)**.8*np.clip(n*1.9-.35,0,1)*k*np.clip(q*14,0,1);a=np.clip(a,0,.95)[...,None];return I*(1-a)+np.array(col,F)*a
def kemuri(I,f,x,y,h=330,w=15,k=.5,col=(.62,.61,.60),seed=0.):
    """細くゆらぐ煙。根もとは糸のようで、上へ行くほどほどけて消える"""
    q=np.clip((y-Y)/h,0,1.2);a=np.zeros((H,W),F)
    for i,(p,s) in enumerate(((0.,1.),(1.9,.7),(3.7,.5))):
        ph=seed+p-f*.040;c=x+h*(.050*np.sin(q*5.2+ph)*q+.040*np.sin(q*10.5+ph*1.7+i)*q**1.5+.045*(i-1)*q*q+.07*q*q);ww=w*(.16+.75*q*q+.35*q);a=np.maximum(a,s*np.exp(-((X-c)/ww)**2)*(.35/(.35+q)))
    a=a*(Y<y)*np.clip(q*30,0,1)*np.clip(1.05-q,0,1)**1.4*(.8+.2*np.sin(q*9-f*.11+seed))*k;a=np.clip(cv2.GaussianBlur(a.astype(F),(0,0),1.2),0,.9)[...,None];return I*(1-a)+np.array(col,F)*a
def snap(P,k): return [p for p in P if p['id']==k][0]
def shake(I,dx,dy,z=1.03): return cv2.remap(I,((X-W/2)/z+W/2+dx).astype(F),((Y-H/2)/z+H/2+dy).astype(F),1,borderMode=cv2.BORDER_REFLECT)
