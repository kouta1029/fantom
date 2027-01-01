import sys; sys.path.insert(0,'/home/claude/bl'); 
from common import *
from PIL import Image, ImageFilter
def blur(a,r):
    from scipy.ndimage import gaussian_filter
    return np.stack([gaussian_filter(a[...,c],r,mode='nearest') for c in range(3)],-1)
def film(a,exp=0,bloom=.12,hal=.05,grain=.018,vig=.28,con=1.08,sat=1.0,teal=.02,seed=0,lift=0.0):
    h,w,_=a.shape; a=np.nan_to_num(a)*2**exp; k=w/1920
    br=np.maximum(a-.8,0); br=np.minimum(br,12)
    a=a+bloom*(blur(br,10*k)*.5+blur(br,38*k)*.32+blur(br,110*k)*.18)*1.6
    a=a+blur(br,22*k)*np.array([hal,hal*.28,hal*.10])
    # AgX風の肩: 単純なフィルム曲線
    m=np.array([[.856,.0951,.0483],[.1373,.7612,.1014],[.1112,.0768,.8113]]); x=np.maximum(a@m.T,1e-10)
    lo,hi=-12.47393,4.026069; x=(np.clip(np.log2(x),lo,hi)-lo)/(hi-lo); x2=x*x;x4=x2*x2
    x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    im=np.linalg.inv(m); y=x@im.T; y=np.clip(y,0,1)
    l=(y*np.array([.2126,.7152,.0722])).sum(-1,keepdims=True); y=l+(y-l)*sat*1.18
    y=np.clip((y-.5)*con+.5,0,1)*(1-lift)+lift
    y=y+(1-l)*np.array([-teal*.5,teal*.25,teal])*(1-(2*l-1)**2)
    yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2)*.75); y=y*(1-vig*np.clip(r-.35,0,1)**1.6)[...,None]
    g=np.random.default_rng(seed).normal(0,1,(h,w)); from scipy.ndimage import gaussian_filter; g=gaussian_filter(g,.7*max(k,.5)); g/=g.std(); y=y+(g*grain*(1-.55*l[...,0]))[...,None]
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def save(name,out=None,**k):
    a=load('/home/claude/bl/out/'+name); im=Image.fromarray(film(a,**k)); im.save(out or f'/home/claude/bl/out/{name}.jpg',quality=92); return a
if __name__=='__main__':
    for n in sys.argv[1:]:
        k={}
        if ':' in n: n,q=n.split(':'); k=dict((x.split('=')[0],float(x.split('=')[1])) for x in q.split(','))
        a=save(n,**k); print(n,'mean',round(float(a.mean()),4),'p99',round(float(np.percentile(a,99)),3))
