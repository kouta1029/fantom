from look3 import *
f=lambda i:cv2.resize(i,(800,450),interpolation=cv2.INTER_AREA)
a=[f(dawn(load('o/a030.exr'),t=1.)),f(dusk(load('r/h3.exr'))),f(night(load('r/night.exr'),0,MOON=(.60,.52,.155))),f(night(load('r/pillar.exr'),0))]
cv2.imwrite('o/t.jpg',np.clip(np.vstack([np.hstack(a[i:i+2]) for i in(0,2)])[...,::-1],0,255).astype(np.uint8))
