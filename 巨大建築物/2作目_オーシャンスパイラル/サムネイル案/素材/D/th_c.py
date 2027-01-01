"""サムネイルの仕上げ: 水のかすみ、にじみ、漂う粒、文字。 th_c.py 絵.png 奥行き 出力.jpg"""
import sys,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/claude/bl'); from comp import rd
src,zn,out=sys.argv[1:4]; im=cv2.imread(src,-1)[...,:3][...,::-1].astype(np.float32)/65535; H,W=im.shape[:2]; k=H/1440; z=rd(zn,'Depth').astype(np.float32); z=z[...,0] if z.ndim==3 else z; z=cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST); G=lambda a,s:cv2.GaussianBlur(a,(0,0),s*k)
L=im**2.2; far=z>1e4; zz=np.minimum(z,600)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); y=yy/H; x=xx/W
hz=np.array([.012,.105,.165],np.float32)*(1.25-.75*y)[...,None]; f=(1-np.exp(-np.maximum(zz-70,0)/620))*.62; f=np.where(far,0,f); L=L*(1-f[...,None])+hz*f[...,None]
# にじみ
br=np.maximum(L-.45,0)*np.array([1,.80,.52],np.float32); L=L+G(br,7)*.30+G(br,28)*.30+G(br,110)*.42
# 上から差す光
rng=np.random.default_rng(3); a=np.arctan2(xx-W*.56,yy+H*.55); n1=np.interp(a.ravel(),np.linspace(-1.6,1.6,400),cv2.GaussianBlur(rng.random((1,400)).astype(np.float32),(0,0),3.2)[0]).reshape(H,W); n1=np.clip((n1-n1.min())/(n1.max()-n1.min())-.45,0,1)*np.exp(-y*2.1); L=L+n1[...,None]*np.array([.05,.24,.30],np.float32)*.55
# 漂う粒(ピントの外れたものも)
p=np.zeros((H,W),np.float32)
for r_,n_,v in((1.3,420,.35),(2.4,120,.30),(6,26,.10),(13,9,.05)):
    q=np.zeros((H,W),np.float32)
    for _ in range(n_): cv2.circle(q,(int(rng.uniform(0,W)),int(rng.uniform(0,H*.95))),max(1,int(r_*k)),float(v*rng.uniform(.4,1)),-1,cv2.LINE_AA)
    p+=G(q,r_*.35)
L=L+(p*G(far.astype(np.float32),.8))[...,None]*np.array([.55,.85,1.],np.float32)
# 下を暗くして文字の場所に
d=1-.80*np.clip((y-.60)/.34,0,1)**1.3; L=L*d[...,None]; v=1-.32*np.clip(np.hypot((x-.5)*1.1,(y-.46)*.9)/.62,0,1)**3; L=L*v[...,None]
o=np.clip(L*1.12,0,None); o=o/(1+np.maximum(o-.75,0)); o=np.clip(o,0,1)**(1/2.2); g=o.mean(-1,keepdims=True); o=np.clip(g+(o-g)*1.14,0,1); o=np.clip(o+rng.normal(0,.010,(H,W,1)).astype(np.float32),0,1)
I=Image.fromarray((o*255+.5).astype(np.uint8)); I.save(out)
