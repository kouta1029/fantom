from comp import *
import sys
def b():
    dr=sys.argv[2] if len(sys.argv)>2 else '/root/w/o'
    I,s=night(dr,'b',gain=1.0,glow=.75,embers=200);N=tone(I,1.1,1.2)
    d=np.minimum(L(dr,'b','day'),1.5);sl=s;sky=d*(1-sl)
    cl=fbm(12,2.2,7);g=np.clip(Y/H,0,1)[...,None];sk=(np.array([.10,.17,.42],F)*(1-g)+np.array([1.25,.66,.22],F)*g**1.1);c=np.clip((cl-.45)*2.6,0,1)[...,None];sk=sk*(1-.55*c)+np.array([1.35,.72,.34],F)*c*.55*(.4+.8*g)
    A=tone(d*sl*1.15+sk*(1-sl),1.15,1.22)
    # 天主の中心を通る斜めの境目
    J=json.load(open(f'{dr}/b_pts.json'));cx=J['cx']*W;t=(X-(cx-(Y-H*.5)*.16));m=np.clip(t/2.5+.5,0,1)[...,None];x=A*(1-m)+N*m
    e=np.exp(-(t/5)**2)[...,None];gl=np.exp(-np.abs(t)/45)[...,None]*.35;x=x*(1-e)+e*np.array([1,.96,.82])+gl*np.array([1,.55,.15])*(1-e);save('/root/w/out/bg_b.png',np.clip(x,0,1))
def a():
    dr=sys.argv[2] if len(sys.argv)>2 else '/root/w/o'
    I,s=night(dr,'a',gain=1.0,glow=.95,moon=.75,embers=170);save('/root/w/out/bg_a.png',tone(I,1.15,1.2))
def c():
    I,s=night('/root/w/o','b',gain=.9,glow=.95,embers=260);J=json.load(open('/root/w/o/b_pts.json'))
    sh=int(J['cx']*W-W/2);I=cv2.copyMakeBorder(I.astype(F),0,0,0,sh,cv2.BORDER_REFLECT)[:,sh:sh+W];I=bl(I,1.3)*(.86-.25*np.clip(np.abs(X/W-.5)*2,0,1)**2)[...,None]
    M=rd('/root/w/o/men.exr');al=M[...,3:];I=I*(1-al)+M[...,:3]*.9*al
    # 炎の逆光で縁を光らせる
    ed=np.clip(al[...,0]-bl(al[...,0],7),0,1)*al[...,0];I=I+(ed**1.2)[...,None]*np.array([1.3,.42,.08],F)
    from numpy import load
    Z=load('/root/w/o/torch.npz')
    for i,(tx,ty) in enumerate(TIP):
        T=sharp(cv2.resize(Z[f'arr_{i}'],None,fx=1.35,fy=1.25));hh,ww=T.shape;q=np.zeros((H,W),F);X0,Y0=int(tx*W-ww/2),int(ty*H-455*1.25)
        a,b=max(0,-X0),max(0,-Y0);xe,ye=min(W,X0+ww),min(H,Y0+hh);q[Y0+b:ye,X0+a:xe]=T[b:ye-Y0,a:xe-X0];C=color(q)*np.array([.85,.66,.5],F);k=np.clip(q*1.7,0,1)[...,None]*.85;I=I*(1-k)+C*1.2+bl(C,22)*.5+bl(C,80)*.6
    save('/root/w/out/bg_c.png',tone(I,1.1,1.2))
TIP=json.load(open('/root/w/o/tip.json')) if os.path.exists('/root/w/o/tip.json') else []
globals()[sys.argv[1]]()
