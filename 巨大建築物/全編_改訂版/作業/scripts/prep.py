import sys;sys.path.insert(0,'scripts')
from lib import *
import glob
r=np.random.default_rng(12);a=np.zeros((H*2,W*2),np.float32)
for n,s in((2600,.35),(500,.8),(70,1.6)):
    y=r.integers(4,H*2-4,n);x=r.integers(4,W*2-4,n);a[y,x]+=s*r.uniform(.4,1,n)
b=np.asarray(Image.fromarray(np.clip(a*160,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32)*3.2
m=np.asarray(Image.fromarray(np.clip(b,0,255).astype('uint8')).resize((W,H),Image.LANCZOS)).astype(np.float32)
y=np.linspace(0,1,H)[:,None];o=np.stack([5+3*y+m*.9,8+4*y+m*.95,14+7*y+m],-1)+r.normal(0,.7,(H,W,1));Image.fromarray(np.clip(o,0,255).astype('uint8')).save(P+'space_plain.png')
g=Image.open(glob.glob('seq/globe/*.png')[0]).convert('RGBA');g.save(P+'globe.png');g.rotate(-90,Image.BICUBIC).save(P+'globev.png')
