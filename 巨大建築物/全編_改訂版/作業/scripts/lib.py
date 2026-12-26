import sys,os,json,math,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1920,1080,24
Fo='C:/Windows/Fonts/';V1='../../第1章_宇宙エレベーター/作業/';P='plates/'
FG=(238,242,245);MU=(150,168,184);AC=(255,186,84);CY=(108,194,220);RD=(238,98,72);LN=(96,116,134);INK=(27,45,78)
def ss(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def lin(a,b,t):return min(1,max(0,(t-a)/(b-a)))
def out(a,b,t):
    x=lin(a,b,t);return 1-(1-x)**3
def ap(t,a,d=.4):return ss(a-.05,a-.05+d,t)
def mix(a,b,u):return a+(b-a)*u
@functools.lru_cache(None)
def font(sz,w=700,serif=0):
    f=ImageFont.truetype(Fo+('NotoSerifJP-VF.ttf' if serif else 'NotoSansJP-VF.ttf'),sz);f.set_variation_by_axes([w]);return f
@functools.lru_cache(24)
def img(p):
    m=Image.open(p);return m.convert('RGBA' if m.mode in('RGBA','LA','P') else 'RGB')
@functools.lru_cache(40)
def scaled(p,w,h):return img(p).resize((w,h),Image.LANCZOS)
@functools.lru_cache(400)
def layer(s,sz,col,w=700,serif=0,shadow=0,track=0):
    f=font(sz,w,serif);adv=[f.getlength(c)+track for c in s];tw=int(sum(adv))+80;L=Image.new('L',(tw,sz*2+40),0);d=ImageDraw.Draw(L)
    if track:
        x=40
        for ch,a in zip(s,adv):d.text((x,20+sz),ch,font=f,fill=255,anchor='lm');x+=a
    else:d.text((40,20+sz),s,font=f,fill=255,anchor='lm')
    if shadow:
        q=L.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*shadow)));B=Image.new('RGBA',L.size,(0,0,0,0));B.putalpha(q);T=Image.new('RGBA',L.size,(*col,0));T.putalpha(L);return Image.alpha_composite(B,T)
    T=Image.new('RGBA',L.size,(*col,0));T.putalpha(L);return T
def text(im,s,x,y,sz,col=FG,a=1,anc='m',**k):
    if a<=.004 or not s:return 0
    if 28<sz<44:sz=min(44,round(sz*1.2))      # 小さな注記もスマホで読める大きさに
    L=layer(s,int(sz),tuple(int(v) for v in col),**k);w=L.width-80;x0={'m':x-w/2,'l':x,'r':x-w}[anc]-40
    m=L.getchannel('A');m=m if a>=1 else m.point(lambda v:int(v*a));im.paste(L.convert('RGB'),(round(x0),round(y-20-sz)),m);return w
def tw(s,sz,w=700):return font(int(sz),w).getlength(s)
def put(im,L,x,y,a=1):
    m=L.getchannel('A');m=m if a>=1 else m.point(lambda v:int(v*a));im.paste(L.convert('RGB'),(round(x),round(y)),m)
def crop(src,x,y,w):
    k=w/W;return src.transform((W,H),Image.AFFINE,(k,0,x,0,k,y),Image.BICUBIC).convert('RGB')
def dr(im,bb,col,a,fn):
    'bb範囲に2倍解像度で描いて縮小する。fn(d,f): f(x,y)で座標変換'
    if a<=.004:return
    x0,y0,x1,y1=max(0,int(bb[0])-3),max(0,int(bb[1])-3),min(W,int(bb[2])+4),min(H,int(bb[3])+4)
    if x1<=x0 or y1<=y0:return
    M=Image.new('L',((x1-x0)*2,(y1-y0)*2),0);fn(ImageDraw.Draw(M),lambda x,y:((x-x0)*2,(y-y0)*2));M=M.reduce(2)
    if a<1:M=M.point(lambda v:int(v*a))
    im.paste(tuple(int(v) for v in col),(x0,y0,x1,y1),M)
def seg(im,p,q,col,a=1,w=2,prog=1,dash=0,off=0):
    if a<=0 or prog<=0:return
    q=(mix(p[0],q[0],prog),mix(p[1],q[1],prog));L=math.dist(p,q)
    if L<.5:return
    def fn(d,f):
        g=lambda s:f(mix(p[0],q[0],s/L),mix(p[1],q[1],s/L))
        if dash:
            s=-(off%dash) if off else 0
            while s<L:
                u,v=max(0,s),min(L,s+dash*.55)
                if v>u:d.line([g(u),g(v)],fill=255,width=round(w*2))
                s+=dash
        else:d.line([g(0),g(L)],fill=255,width=round(w*2))
    m=w/2+2;dr(im,(min(p[0],q[0])-m,min(p[1],q[1])-m,max(p[0],q[0])+m,max(p[1],q[1])+m),col,a,fn)
def poly(im,pts,col,a=1,w=2,closed=False,fill=False,prog=1):
    if a<=0 or prog<=0:return
    if prog<1:
        n=max(2,int(len(pts)*prog));pts=pts[:n]
    if closed:pts=list(pts)+[pts[0],pts[1]]
    xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    dr(im,(max(-50,min(xs))-w,max(-50,min(ys))-w,min(W+50,max(xs))+w,min(H+50,max(ys))+w),col,a,(lambda d,f:d.polygon([f(*p) for p in pts],fill=255)) if fill else (lambda d,f:d.line([f(*p) for p in pts],fill=255,width=round(w*2),joint='curve')))
def circ(im,x,y,r,col,a=1,w=0):
    def fn(d,f):
        b=f(x-r,y-r)+f(x+r,y+r)
        d.ellipse(b,outline=255,width=round(w*2)) if w else d.ellipse(b,fill=255)
    if r>0:dr(im,(x-r,y-r,x+r,y+r),col,a,fn)
def arc(im,x,y,r,a0,a1,col,a=1,w=3,dash=0):
    n=max(4,int(abs(a1-a0)/2)+2);pts=[(x+r*math.cos(math.radians(mix(a0,a1,k/(n-1)))),y-r*math.sin(math.radians(mix(a0,a1,k/(n-1))))) for k in range(n)]
    if dash:
        for k in range(0,n-1,2):poly(im,pts[k:k+2],col,a,w)
    else:poly(im,pts,col,a,w)
def rect(im,b,col,a=1,r=0,w=0):
    x0,y0,x1,y1=b
    if x1-x0<.5 or y1-y0<.5:return
    dr(im,b,col,a,lambda d,f:d.rounded_rectangle(f(x0,y0)+f(x1,y1),r*2,**(dict(outline=255,width=round(w*2)) if w else dict(fill=255))))
def arrow(im,p,q,col,a=1,w=5,prog=1,h=20):
    if a<=0 or prog<=0.02:return
    q=(mix(p[0],q[0],prog),mix(p[1],q[1],prog));L=math.dist(p,q)
    if L<4:return
    ux,uy=(q[0]-p[0])/L,(q[1]-p[1])/L;h=min(h,L);seg(im,p,(q[0]-ux*h*.8,q[1]-uy*h*.8),col,a,w)
    poly(im,[q,(q[0]-ux*h-uy*h*.55,q[1]-uy*h+ux*h*.55),(q[0]-ux*h+uy*h*.55,q[1]-uy*h-ux*h*.55)],col,a,1,fill=True)
def cable(im,x,y0,y1,w=1.8,a=1,auto=True,col=(205,210,214)):
    y0,y1=max(0,int(y0)),min(H,int(y1))
    if y1<=y0 or a<=0 or x<2 or x>W-3:return
    c0=int(math.floor(x-w/2));c1=int(math.ceil(x+w/2));b=np.asarray(im.crop((c0,y0,c1,y1))).astype(np.float32)
    cov=np.clip(np.minimum(np.arange(c0,c1)+1,x+w/2)-np.maximum(np.arange(c0,c1),x-w/2),0,1)[None,:,None]*a
    if auto:
        l=b.mean((1,2));k=max(1,min(41,len(l)|1));l=np.convolve(np.pad(l,k//2,'edge'),np.ones(k)/k,'valid')[:len(l)]
        q=np.clip((l-95)/50,0,1)[:,None,None];c=np.array(col)*(1-q)+np.array([38,42,47])*q
    else:c=np.array(col,np.float32)
    im.paste(Image.fromarray(np.clip(b*(1-cov)+c*cov,0,255).astype('uint8')),(c0,y0))
@functools.lru_cache(None)
def grad(top,bot,seed=1,amp=1.2):
    t=np.linspace(0,1,H)[:,None,None];g=np.array(top)*(1-t)+np.array(bot)*t+np.zeros((H,W,3));g+=np.random.default_rng(seed).normal(0,amp,(H,W))[...,None]
    return Image.fromarray(np.clip(g,0,255).astype('uint8'))
def dark():return grad((13,19,28),(27,38,51)).copy()
@functools.lru_cache(None)
def _pap():
    r=np.random.default_rng(5);g=np.zeros((H,W),np.float32)
    for k,a in((8,2.2),(60,2.0),(1,1.6)):
        n=Image.fromarray(r.normal(128,40,(H//k+1,W//k+1)).clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC);g+=(np.asarray(n).astype(np.float32)-128)/40*a
    return Image.fromarray(np.clip(np.array([238,230,212])+g[...,None],0,255).astype('uint8'))
def paper():return _pap().copy()
@functools.lru_cache(None)
def vmask(kind,s):
    y=np.arange(H)[:,None]/H;x=np.arange(W)[None]/W
    a={'b':np.clip((y-.62)/.38,0,1)**1.3*np.ones((1,W)),'l':np.clip(1-x/.62,0,1)**1.2*np.ones((H,1)),'all':np.ones((H,W)),'t':np.clip(1-y/.3,0,1)**1.3*np.ones((1,W)),'c':np.exp(-(((x-.5)/.42)**2+((y-.5)/.34)**2)**1.2)}[kind]
    return Image.fromarray((a*255*s).astype('uint8'))
def shade(im,kind,s,a=1,col=(6,10,17)):
    if a<=0:return
    m=vmask(kind,s);im.paste(col,(0,0,W,H),m if a>=1 else m.point(lambda v:int(v*a)))
def concept(im,s='構想イメージ',a=1):text(im,s,W-64,H-62,32,(236,240,243),a,'r',w=500,shadow=1.6)
def src(im,s,a=1,col=MU):text(im,s,80,86,38,col,a,'l',w=600)
def cap(im,s,sub='',a=1,sz=92,y=H-118):
    if a<=0:return
    shade(im,'b',.72,a);text(im,s,78,y,sz,(255,255,255),a,'l',w=800,shadow=1.4)
    if sub:text(im,sub,82,y-sz*.98,38,(214,222,229),a,'l',w=600,shadow=1.4)
NF={}
def sq(name,n):
    'n: 1始まりの実数コマ番号。端数は隣のコマと混ぜる'
    if name not in NF:
        d={'v01':V1+'v01/','sea':V1+'sea/','sta':V1+'sta/'}.get(name,f'seq/{name}/');f=sorted(x for x in os.listdir(d) if x[0].isdigit());NF[name]=(d,f)
    d,f=NF[name];n=min(len(f),max(1,n));i=int(n);u=n-i
    a=_fr(d+f[i-1])
    return a if u<.03 or i>=len(f) else (_fr(d+f[i]) if u>.97 else Image.blend(a,_fr(d+f[i]),u))
@functools.lru_cache(6)
def _fr(p):
    m=Image.open(p);return m.convert('RGBA' if m.mode=='RGBA' else 'RGB')
def nseq(name):sq(name,1);return len(NF[name][1])
def full(m,z=1,cx=.5,cy=.5):
    if abs(z-1)<1e-4:return m.copy()
    w,h=m.size;ww=w/z;hh=h/z;x=(w-ww)*cx;y=(h-hh)*cy;return m.resize((W,H),Image.BICUBIC,box=(x,y,min(w,x+ww),min(h,y+hh)))
def spr(m,s):return m if abs(s-1)<.002 else m.resize((max(1,round(m.width*s)),max(1,round(m.height*s))),Image.BICUBIC if s>.5 else Image.LANCZOS)
def fade(im,a,col=(0,0,0)):return im if a<=0 else Image.blend(im,Image.new('RGB',im.size,col),a)
