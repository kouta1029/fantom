import sys,os
from shots import *
out=sys.argv[1]; w,h,sp=map(int,sys.argv[2:5]); setup(w,h,sp); c.adaptive_threshold=0; S.render.threads_mode='FIXED'; S.render.threads=2
for t in sys.argv[5:]: render(float(t),f'{out}/t{float(t):05.1f}.exr')
