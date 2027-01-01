import sys; from comp import *; from water import *; from PIL import Image
# pv.py 出力 幅 "layerA*1+layerB*.5|exp=0.3" ...
o=sys.argv[1]; w=int(sys.argv[2]); ims=[]
for q in sys.argv[3:]:
    k={}
    if '|' in q: q,r=q.split('|'); k=dict((x.split('=')[0],float(x.split('=')[1])) for x in r.split(','))
    im=0
    for p in q.split('+'):
        n,g=(p.split('*')+['1'])[:2]; a=rd(n); im=im+a[...,:3]*float(g); al=a[...,3:4]
    n=q.split('+')[0].split('*')[0]
    im=fit(np.ascontiguousarray(im),w,w*9//16); ims.append(film(im,0,**k))
Image.fromarray(np.concatenate(ims,0)).save(o,quality=90)
