import sys;sys.path.insert(0,'/root/w/code')
from castle import *
import shots5
from shots import samurai
from shots5 import honoo
import random,math
from mathutils import Vector
W_,H_,spp,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
s=reset();mats();mat('taim',(1,.6,.25),.9,emit=((1,.36,.07),7.5))
for sg,top,seed,hat in((-1,(.030,.045,.10),1,False),(1,(.10,.022,.018),4,False)):
    x=sg*1.02;y=3.2
    # 外側の手に松明を高く持つ
    A=((.12,-.01,.64),(.10,.05,.53),(-.12,-.01,.64),(-.10,.05,.53))
    up=((sg*.185,.03,.70),(sg*.215,.07,.84));o=((-sg*.13,-.01,.64),(-sg*.10,.05,.53))
    A=(*up,*o) if sg>0 else (*o,*up)
    samurai((x,y,0),-sg*-.12,1.70,step=.25*sg,top=top,bot=(.02,.02,.024),arms=A,res=.0065,wings=True,seed=seed)
    hx,hy=x+sg*.215*1.7,y+.07*1.7
    c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0)
    shots5.solid('te',[(1,hx,hy,.86*1.7,0,0,0,.05,.05,.055)],.01,.006,M['skin'])
    box(hx,hy,1.18,.045,.045,.80,'wood');box(hx,hy,1.90,.10,.10,.12,'wood')
    if len(sys.argv)>5: honoo(hx,hy,1.97,1.25,1.3+sg,.7)
    light('t','POINT',(hx,hy+.15,2.22),42,(1,.42,.12),.12)
flush()
world((.02,.02,.04),(.05,.03,.03),1.)
light('fire','AREA',(0,9,4.6),3200,(1,.40,.10),4.,target=(0,3,1.3))
light('fl','AREA',(-3,-3,3),18,(.45,.6,1),3.,target=(0,3,1.2));
for q in D.objects:
    if q.type=='LIGHT': q.visible_camera=False
camera((0,-.25,1.42),(0,3.2,1.50),36);C.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as w2
print('TIP',[tuple(w2(s,C.scene.camera,Vector((sg*(1.02+.3655),3.319,2.0)))) for sg in(-1,1)],flush=True)
s.render.film_transparent=True;shoot(out,W_,H_,spp)
