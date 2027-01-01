from sea import *
from cmesh import *
"""海面のカット"""
UP=57.; CS=CZ+UP; RW=math.sqrt(250**2-CS**2)      # 屋根が45m出る高さ。水面での半径
_S={}
def ocean(key,**k):
    if key not in _S: _S[key]=Sea(**k)
    return _S[key]
def head(detail=0): 
    if ('h',detail) not in _S: _S['h',detail]=move(city(detail),(0,0,UP))
    return _S['h',detail]
def headup(detail=0):
    if ('u',detail) not in _S:
        import port; _S['u',detail]=port.above(head(detail))
    return _S['u',detail]
def ghead():
    if 'gh' not in _S: _S['gh']=move(glass(),(0,0,UP))
    return _S['gh']
def comp_sea(S,cam,P,Wt,obj,od,mir,und=None,ss=2,ring=(0,0,RW,6.,.0),far=2600.,mc=(0,0)):
    im,z,_=S.draw(cam,P,Wt,ss=ss,mir=mir,mc=mc,und=und,ring=ring,far=far); f=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(cam.f*W))**2+((np.arange(H)+.5-H/2)[:,None]/(cam.f*W))**2+1); zs=z*f; a=obj[...,3:4]*(od<zs+.4)[...,None]; vis=cv2.blur((od<zs+.4).astype(np.float32),(3,3))[...,None]; return obj[...,:3]*vis+im*(1-obj[...,3:4]*vis),zs
SUN1=dict(el=4.2,az=4.0)
def dusk(k=0.,**a):
    q=dict(hor='#FFAE58',mid='#C2828A',zen='#2E4C7A',sun='#FFB066',glow=1.5,cov=.50,cs='#54506C',cl='#FFB884',opp='#8580A4',k=.9,cg=1.25); q.update(SUN1); q.update(a); return skyP(q.pop('hor'),q.pop('mid'),q.pop('zen'),q.pop('sun'),q.pop('glow'),q.pop('el'),q.pop('az'),q.pop('cov'),q.pop('cs'),q.pop('cl'),q.pop('opp'),q.pop('k'),q.pop('cg'))
@shot('0-3a',3.0)
def s03():
    S=ocean('d',wind=7.5,ang=1.2,amp=.9,swell=1.2)
    def f(t,i):
        c=lookcam((0,-7*t,5.4+.12*t),(7,100,6.6),34,.0); S.at(t+4); im,_,_=S.draw(c,dusk(),watP('#0B2A3A','#2A6A6A',.62,5.,5e-5),ss=3); return film(im,i,exp=0,bloom=.2)
    return f
def dome(cam,P,g0,g1,n=8,sun=None,detail=0,gk=.5,sig=None,wat=None):
    """屋根(骨組みとガラスと中の街)。色と覆い、奥行き、水への映りこみ"""
    M=head(detail);G=ghead(); a,z=draw(M,cam,n,g0=g0,g1=g1,near=2.); g_,gz=draw(G,cam,4,g0=g0*gk,near=2.); a=a.copy(); a[...,:3]=a[...,:3]*(1-.06*g_[...,3:4])+g_[...,:3]; tint=.10*g_[...,3:4]*(1-a[...,3:4]); a[...,3:4]=a[...,3:4]+tint; z=np.where((a[...,3]>.02)&(z>9e5),gz,z)
    b,_=draw(headup(detail),cam,max(3,n//2),g0=g0,g1=g1,near=2.,mirror=True); return a,z,b
@shot('1-1',10.0)
def s11():
    S=ocean('d',wind=7.5,ang=1.2,amp=.9,swell=1.2); P=dusk(cov=.56,hor='#FF9C4A',mid='#8E6560',zen='#232C40',opp='#5C4A52',cs='#3E3848',cl='#FFA45C',glow=2.2,k=.75); Wt=watP('#08202C','#205456',.62,2.4,4e-5)
    try: dk=zoom  # 甲板の層
    except Exception: dk=None
    L=None
    try: a=rd('deck_key');b=rd('deck_fill')[...,:3]; L=np.concatenate([a[...,:3],b,a[...,3:4]],-1)
    except Exception as e: print('甲板なし',e)
    r=np.random.default_rng(5)
    def f(t,i):
        sw=.012*math.sin(t*.62+.4)+.004*math.sin(t*1.31); pt=.0045*math.sin(t*.83+1); d=1010-9.5*t; c=lookcam((-30,-d,10.2+.35*math.sin(t*.62)),(-1.2,-d+100,10.2+2.1+pt*100),46,sw); S.at(t+4)
        g0=np.array([1.,.62,.48],np.float32)*.010; o,z,m=dome(c,P,g0,.50*ss(-2,9,t)+.10,8); im,_=comp_sea(S,c,P,Wt,o,z,m,ss=2,ring=(0,0,RW,5.,.35))
        im=birds(im,c,t,n=8,cen=(-14,-925,24),col=.02,sp_=.36)
        if L is not None:
            x=zoom(L,1.04,.5,.5,dx=2.5*math.sin(t*1.1),dy=2*math.sin(t*1.7+1)); im=x[...,:3]*np.array([1.,.62,.34],np.float32)*1.15+x[...,3:6]*np.array([.52,.42,.55],np.float32)*.5+im*(1-x[...,6:7])
        return film(im,i,exp=-.12,bloom=.17,hal=.012,con=1.12)
    return f
def birds(im,c,t,n=6,seed=3,cen=(20,-560,46),col=.05,sp_=1.,size=1.):
    """逆光のカモメ。羽ばたきと滑空をくり返す"""
    r=np.random.default_rng(seed); K=2; m=np.zeros((H*K,W*K),np.uint8); up=np.array([0,0,1.])
    for k in range(n):
        p=np.array(cen)+r.normal(0,1,3)*np.array([46,60,11])*sp_+np.array([-7.5,2.,.4])*t*sp_*.6+np.array([0,0,1.5*math.sin(t*.7+k)]); gl=.5+.5*math.sin(t*.9+k*1.7); fl=math.sin(t*(8.+k*.5)+k*2)*gl+.18*(1-gl); hd=np.array([-.96,.25,.03]); sd=np.array([.25,.96,0])+up*.18*math.sin(t*.6+k); s=size; P=[]
        for w_ in(-1,1):
            e=p+(sd*w_*.27+up*(.07+.17*fl))*s; P.append(np.array([p+hd*.08*s,e+hd*.10*s,p+(sd*w_*.64+up*(.03+.36*fl-.05*abs(fl))-hd*.13)*s,e-hd*.045*s,p-hd*.10*s]))
        P.append(np.array([p+hd*.27*s,p+hd*.18*s+up*.045*s,p+up*.055*s,p-hd*.20*s+up*.02*s,p-hd*.32*s,p-hd*.18*s-up*.03*s,p-up*.055*s,p+hd*.18*s-up*.02*s]))
        for q in P:
            u,z=c.proj(q)
            if z.min()>5: cv2.fillPoly(m,[np.round(u*K*16).astype(np.int32)],255,cv2.LINE_AA,4)
    a=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*.92; return im*(1-a)+a*col*np.array([.6,.4,.4],np.float32)
if __name__=='__main__': main()
