# 映画版(0:00〜0:25)の合成: 連番に、しぶき、着水の泡、濁り、舞う泥、色づくり、深度計を重ねる
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp as C
from path import sub as _sub
from comp import *
_x,_y=C._x,C._y;SEQ='seq_film';A3=lambda *v:np.array(v,np.float32)
def seq(f):
    p=f'{SEQ}/desc_b/{f:04d}.jpg';p=p if os.path.exists(p) else f'{SEQ}/desc/{f:04d}.jpg'      # 描き直したコマがあれば、そちらを使う
    return np.asarray(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),np.float32)/255
def blur(A,r,k=4):
    I=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).resize((W//k,H//k),Image.BOX).filter(ImageFilter.GaussianBlur(r/k)).resize((W,H),Image.BICUBIC);return np.asarray(I,np.float32)/255
def lum(A):return (A@A3(.25,.6,.15))[...,None]
def film_grain(f,L,k):
    g=np.random.default_rng(f).normal(0,1,(H//2+1,W//2+1)).astype(np.float32);return np.asarray(Image.fromarray(g).resize((W,H),Image.BICUBIC))[...,None]*k*(1-.5*np.clip(L,0,1))
def fringe(A):                            # レンズのわずかな色ずれ
    R_=np.asarray(Image.fromarray((np.clip(A[...,0],0,1)*255).astype(np.uint8)).resize((W+4,H+2),Image.BICUBIC).crop((2,1,W+2,H+1)),np.float32)/255;A=A.copy();A[...,0]=R_;return A
# ── 海の上: しぶきと、逆光のもや
_g=np.random.default_rng(31);SP=[]
for k in range(90):
    t0=_g.uniform(-.7,2.75);cx=cam(max(0,t0))[0][0];d=_g.uniform(5,34)*(1 if t0<2.2 else .55);sd=_g.uniform(-.62,.62)*d;n=int(_g.integers(120,330));w=_g.uniform(1.0,3.4)
    o=np.c_[cx-d+_g.normal(0,.35,n),sd+_g.normal(0,w,n),_g.uniform(-.2,.45,n)];v=np.c_[_g.normal(3.2,1.3,n),_g.normal(-.9,.9,n),np.abs(_g.normal(2.4,1.5,n))+.4];SP.append((t0+_g.uniform(0,.35,n),o,v,np.clip(_g.lognormal(-4.35,.6,n),.004,.06),_g.uniform(.5,1.25,n)))
SP=[np.concatenate([s[i] for s in SP]) for i in range(5)]
def spray(t):
    b0,b1=basis(max(0,t-.32/24)),basis(t);u=t-SP[0];ok=(u>.02)&(u<SP[4]);o,v,r,u=SP[1][ok],SP[2][ok],SP[3][ok],u[ok];life=u/SP[4][ok]
    pos=lambda s:o+v*s[:,None]*np.exp(-.35*s)[:,None]-np.c_[0*s,0*s,4.9*s*s];X0,Y0,Z0=proj(pos(np.maximum(0,u-.32/24)),b0);X1,Y1,Z1=proj(pos(u),b1)
    I=Image.new('L',(W,H),0);J=Image.new('L',(W,H),0);D=ImageDraw.Draw(I);E=ImageDraw.Draw(J)
    for i in range(len(u)):
        if Z1[i]<.7 or Z0[i]<.7 or not(-90<X1[i]<W+90 and -90<Y1[i]<H+90):continue
        q=b1[4]*r[i]/Z1[i];a=min(1,u[i]*9)*(1-life[i])**.6
        if q<.35:q,a=.6,a*.6
        dr=E if q>7 else D;c=int(255*a*min(1,.95 if q<4 else 4/q));dx,dy=X1[i]-X0[i],Y1[i]-Y0[i]
        if dx*dx+dy*dy<3 or q>7:dr.ellipse((X1[i]-q,Y1[i]-q,X1[i]+q,Y1[i]+q),fill=c)
        else:dr.line((X0[i],Y0[i],X1[i],Y1[i]),fill=int(c*min(1,(q*2+5)/(math.hypot(dx,dy)*.4+q+4))),width=max(1,round(q*1.6)))
    a=np.asarray(I.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255;b=np.asarray(J.filter(ImageFilter.GaussianBlur(5)),np.float32)/255;m=np.asarray(I.resize((W//4,H//4),Image.BOX).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC),np.float32)/255
    return np.clip(a+b*.7+m*1.5,0,1)[...,None]
def sea_look(A,t,f):
    s=spray(t);side=np.clip(1-np.abs(_x-W*.60)/(W*.75),0,1)[...,None];A=A+(A3(1.,.985,.95)*(.72+.35*side)-A)*s*.88
    L=lum(A);H_=blur(np.clip(A-.80,0,1),14)*.8+blur(np.clip(A-.72,0,1),70,8)*1.1;A=A+H_*A3(1.,.95,.85)
    A=np.clip(A,0,None);A=A+(A*A*(3-2*np.clip(A,0,1))-A)*.32;L=lum(A);sh=np.clip(1-L*2.2,0,1);A=A*(1-sh)+A*A3(.80,1.,1.06)*sh+(1-sh)*A*A3(.035,.012,-.03)      # 影は青緑、光はわずかに暖かく
    return A*(1-.26*(1-VG)/.34)+film_grain(f,L,.014)
# ── 着水: 細かい泡の幕が、奥へ抜けながら晴れる
@functools.lru_cache(None)
def turb(seed):                           # すじのある細かい乱れ(1.5倍の大きさ)
    r=np.random.default_rng(seed);w,h=W*3//2,H*3//2;B=np.zeros((h,w),np.float32);g=1.
    for n in(6,12,25,50,100):
        B+=np.asarray(Image.fromarray(r.random((n*9//16+3,n)).astype(np.float32)).resize((w,h),Image.BICUBIC),np.float32)*g;g*=.62
    a,b=np.percentile(B,[2,98]);B=np.clip((B-a)/(b-a),0,1);O=np.zeros((h,w),np.float32)
    for cnt,lo,hi,am in((5200,5,13,.60),(24000,2.4,5.5,.62),(90000,.9,2.4,.55)):      # 大中小の泡を、濃い所ほど多く散らす
        I=Image.new('L',(w,h),0);D=ImageDraw.Draw(I);X=r.random(cnt)*w;Y=r.random(cnt)*h;q=r.uniform(lo,hi,cnt);ke=r.random(cnt)<B[Y.astype(int),X.astype(int)]**1.6
        for x,y,z in zip(X[ke],Y[ke],q[ke]):
            if z>2.4:D.ellipse((x-z,y-z,x+z,y+z),fill=95,outline=205);D.ellipse((x-z*.5,y-z*.65,x-z*.05,y-z*.2),fill=255)
            else:D.ellipse((x-z,y-z,x+z,y+z),fill=int(130+110*r.random()))
        O=np.maximum(O,np.asarray(I.filter(ImageFilter.GaussianBlur(.7)),np.float32)/255*am/.6)
    return np.clip(B*.62+O*.50*(.35+B),0,1)
def zoom(A,s,dx,dy):                      # 中心から広がる
    h,w=A.shape;cw,ch=W/s,H/s;x=(w-cw)/2+dx;y=(h-ch)/2+dy;x=min(max(0,x),w-cw);y=min(max(0,y),h-ch);return np.asarray(Image.fromarray(A).resize((W,H),Image.BICUBIC,box=(x,y,x+cw,y+ch)),np.float32)
def plunge(A,t):
    u=t-TE
    if u<-.12 or u>3.4:return A
    k=ss(-.12,.03,u)*(1-ss(.10,1.05,u))
    if k>0:
        n=np.zeros((H,W),np.float32)
        for j in range(3):                 # 3枚の泡の幕が次々に手前を通りすぎる
            p=(u*1.25+j/3)%1.;w_=math.sin(p*math.pi)**2;n+=zoom(turb(j+1),.72+1.5*p*p+.0,(j-1)*90,-u*180+j*60)*w_
        n=np.clip(n/1.5,0,1);edge=1.02-k*1.12;m=np.clip((n-edge+.16)/.34,0,1);sh=blur(np.repeat(m[...,None],3,2),16)[...,:1];up=np.clip(1.10-_y/H*.62,0,1)[...,None]
        tone=A3(.66,.91,.97)*(.36+.74*n[...,None]**1.4)*up*(1.55-.55*ss(.15,.8,u))+A3(.10,.16,.17)*(1-sh)+np.clip(n[...,None]-.72,0,1)*1.3;A=A*(1-m[...,None])+tone*m[...,None]

    if u>0:                                # 泡の粒(元の版の粒だけを使う)
        I=Image.new('L',(W,H),0);J=Image.new('L',(W,H),0);D=ImageDraw.Draw(I);E=ImageDraw.Draw(J);al=ss(0,.10,u)*(1-ss(.8,2.6,u))
        for x,y,z,r,v,p in BB:
            for g in(0,1):
                r2=r*(.42 if g else .9);z2=z*(1.1+.3*g)+.25*u;yy=y*(1 if not g else -1)-.5+u*v*(1.5-.25*u);xx=(x if not g else -x*.9)*z2*1.02+.05*math.sin(u*7+p+g);X=W/2+1300*xx/z2;Y=H/2-1170*yy/z2+260/z2;q=1300*r2/z2
                if q<.6 or q>46 or X<-60 or X>W+60 or Y<-60 or Y>H+60:continue
                c=int(255*al*min(1,(.8 if z2>1. else .35)*(1.4-z2/7.5)));dr=E if q>12 else D;f2=1+.14*math.sin(u*11+p)
                if q<3.2:dr.ellipse((X-q,Y-q,X+q,Y+q),fill=c)
                else:dr.ellipse((X-q*f2,Y-q/f2,X+q*f2,Y+q/f2),outline=int(c*.50),width=max(1,int(q*.12)),fill=int(c*.10));dr.ellipse((X-q*.42,Y-q*.62,X-q*.06,Y-q*.30),fill=c)
        L=np.maximum(np.asarray(I.filter(ImageFilter.GaussianBlur(.8)),np.float32),np.asarray(J.filter(ImageFilter.GaussianBlur(4)),np.float32))[...,None]/255;A=A+(A3(.72,.92,.96)-A)*L*.80
    return A
# ── 水の中
def silt(A,t):                            # 海底で舞う泥: 近くの灯りを受けた所だけ見える
    k=ss(18.2,19.6,t)
    if k<=0:return A
    n=np.roll(cloud(11),int(-t*46),1)[:H]*.55+np.roll(cloud(12),int(t*31),1)[:H]*.45;n=np.clip((n-.36)/.42,0,1);lo=np.clip((_y/H-.42)/.30,0,1)*np.clip(1.25-_y/H*.45,0,1);G_=blur(np.clip(A,0,1),90,8)
    return A+G_*A3(.95,1.,.88)*(n*lo)[...,None]*1.15*k
def flare(A,t):                           # すれ違う潜水艇の前照灯
    if not 11.5<t<13.1:return A
    b=basis(t);p,d=_sub(t);X,Y,Z=proj((p+d*4.6)[None],b);z=float(Z[0])
    if z<6:return A
    q=np.sqrt((_x-X[0])**2+(_y-Y[0])**2);k=ss(11.5,11.9,t)*min(1.6,70/z);n=.55+.9*cloud(4)[:H];g=np.exp(-(q/(5+420/z))**2)*.55+np.exp(-q/(26+1500/z))*.34*n+np.exp(-q/330)*.10*n;return A+(g*k)[...,None]*A3(.66,.90,1.)
def expo(t):
    a=1.12-.30*ss(3.3,5.2,t);return a+.24*ss(5.2,7.0,t)-.10*ss(7.6,8.8,t)+.50*ss(10.6,12.,t)*(1-ss(16.8,18.4,t))
def look(A,t,cx,cy,f):
    d=np.sqrt(((_x-cx*W)/(W*.62))**2+((_y-cy*H)/(H*.80))**2)[...,None];lit=1-ss(22.2,24.3,t)
    n=(np.roll(cloud(3),int(t*22),1)[:H]*.6+np.roll(cloud(4),int(-t*15),1)[:H]*.4)[...,None];dp=ss(9.5,12.5,t);A=A*(1-.16*n)+(A3(.03,.10,.13)*(1-dp)+A3(.012,.036,.044)*dp)*n*.30*lit
    w=np.clip((d-.62)/.75,0,1);A=A*(1-w)+blur(A,9)*w
    L=lum(A);warm=np.clip((A[...,:1]-A[...,2:]*.75)*2.2,0,1);A=A*(1-.45*np.clip(d-.30,0,1)**1.2*(1-.45*dp));A=np.clip(A,0,None)**1.22*1.22
    A=A*(1-warm)*A3(.72,.98,.98)+A*warm*A3(1.18,.90,.58)
    h=np.clip(L-.34,0,1);H_=blur(np.repeat(h*warm,3,2),36)*2.4+blur(np.repeat(h*warm,3,2),120,8)*2.6;A=A+H_*A3(1.,.52,.22)*(1-.25*dp)
    if t>9:c=np.clip(L-.45,0,1)*(1-warm);A=A+(blur(np.repeat(c,3,2),30)*1.3+blur(np.repeat(c,3,2),130,8)*1.5)*A3(.42,.86,1.)*dp   # 青白い灯りのにじみ
    return fringe(A)+film_grain(f,L,.013*(1-.45*(1-lit)))
def frame(f):
    t=f/24;off=ss(24.55,24.75,t)
    if t>=24.75:A=np.zeros((H,W,3),np.float32)
    else:
        A=seq(f)
        if t<TE:A=sea_look(A,t,f);A=plunge(A,t)
        else:
            A=silt(flare(A,t),t);A=look(A*expo(t),t,.5+.10*math.sin(t*.5)*(1-ss(17,19,t)),.52,f);s=snow(t)
            if s is not None:
                lit=1-ss(22.3,23.6,t);G_=blur(np.clip(A,0,1),60,8);A=A+s*(.50+.75*ss(10.6,12,t)*(1-ss(17,18.5,t)))*lit*np.clip(.45+lum(G_)*3.2,0,1.5)*(1-.35*ss(18,20,t))
            A=plunge(A,t)
        A=A*(1-off)
    im=Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8));gauge(im,t);return im
if __name__=='__main__':
    if sys.argv[1]=='still':
        SEQ=sys.argv[2];os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[4:]):frame(f).save(f'{sys.argv[3]}/{f:04d}.jpg',quality=93)
        sys.exit()
    a,b=int(sys.argv[1]),min(600,int(sys.argv[2]));o=f'out_film/{a:04d}.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','3','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','24',o],stdin=subprocess.PIPE)
    for f in range(a,b):p.stdin.write(frame(f).tobytes())
    p.stdin.close();r=p.wait();r or os.replace(o,f'out_film/{a:04d}.mp4');sys.exit(r)
