import numpy as np,cv2
def film(a,seed=0,exp=.15,bloom=.16,con=1.10,sat=1.12,grain=.016,vig=.30):
    h,w=a.shape[:2]; k=w/1920; a=np.nan_to_num(a)*2**exp; q=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA); br=np.clip(q-.62,0,8); b=sum(cv2.GaussianBlur(br,(0,0),s*k/4)*g for s,g in((14,.45),(48,.33),(130,.22))); a=a+cv2.resize(b,(w,h))*np.array([1.,.86,.68],np.float32)*bloom*2.2
    m=np.array([[.856,.0951,.0483],[.1373,.7612,.1014],[.1112,.0768,.8113]],np.float32); x=np.maximum(a@m.T,1e-10); x=(np.clip(np.log2(x),-12.47393,4.026069)+12.47393)/16.5; x2=x*x;x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    y=np.clip(x@np.linalg.inv(m).T.astype(np.float32),0,1); l=(y@np.array([.2126,.7152,.0722],np.float32))[...,None]; y=l+(y-l)*sat*1.18; y=np.clip((y-.5)*con+.5,0,1)
    y=y+(1-l)*(l>0)*np.array([-.012,.003,.012],np.float32)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2)*.75); y=y*(1-vig*np.clip(r-.35,0,1)**1.6)[...,None]
    g=np.random.default_rng(seed).normal(0,1,(h,w)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),max(.5,.7*k)); g/=g.std(); y=y+(g*grain*(1-.55*l[...,0]))[...,None]
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
