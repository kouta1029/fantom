import sys,os,json;sys.path.insert(0,'/root/w/code')
from castle import *
import shots
from shots import samurai,hill
import fireset
from fireset import w2c,FL,light
from mathutils import Vector
import random
k,W_,H_,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);out='/root/w/o/'+k
s=reset();mats();ZOFF=0;random.seed(1)
if k=='b':
    tenshu();fireset.surround();flush();cam=camera((-48,-72,9),(0,0,37),35);cam.data.shift_x=-.10;cam.data.shift_y=.02
if k=='c':
    tenshu();fireset.surround();flush();cam=camera((-30,-86,6),(0,0,36),30);cam.data.shift_y=-.03
if k=='a':
    top=hill(trees=9000);ZOFF=top-3;cam=camera((-330,-760,75),(0,0,top+14),145);cam.data.shift_x=-.12;cam.data.shift_y=.02
s.render.resolution_x=W_;s.render.resolution_y=H_;C.view_layer.update();Mw=cam.matrix_world.translation
# 炎の出る点（階、窓と軒と棟）
P=[]
def ring(poly,z,g,step,kind,off=.3):
    n=len(poly)
    for i in range(n):
        a,b=np.array(poly[i]),np.array(poly[(i+1)%n]);l=np.linalg.norm(b-a);d=(b-a)/l;nn=np.array([d[1],-d[0]]);mid=(a+b)/2
        if (Mw.x-mid[0])*nn[0]+(Mw.y-mid[1])*nn[1]<=0: continue
        m=max(2,int(l/step))
        for j in range(m): p=a+d*l*(j+.5)/m+nn*off;q=w2c(s,cam,Vector((p[0],p[1],z+ZOFF)));P.append([q.x,1-q.y,q.z,g,kind])
for poly,z,g in FL: ring(poly,z,g,2.1,0)
Z=ZS
for poly,z,g in((grow(KI,1.8),Z+5.2,0),(ringpts(15,12),Z+11.6,1),(ringpts(11.5,9.5),Z+17,2),(ringpts(6,6,8),Z+25,3),(ringpts(4.6,4.6),Z+30.6,4)): ring(poly,z,g,2.6,1)
sc=[w2c(s,cam,Vector((0,0,ZOFF+z))) for z in(Z,Z+33)];json.dump(dict(P=P,h=abs(sc[1].y-sc[0].y),cx=sc[0].x,base=1-sc[0].y,top=1-sc[1].y),open(out+'_pts.json','w'))
win=M['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
def sh(n,q=spp): 
    if not os.path.exists(f'{out}_{n}.exr') or 'f' in sys.argv: shoot(f'{out}_{n}.exr',W_,H_,q)
if k=='b':
    world((.10,.15,.34),(1.25,.60,.22),1.);m=light('s','SUN',(0,0,0),6.5,(1,.60,.28),.02,target=(60,34,-20));win.default_value=1.5;sh('day');D.objects.remove(m);win.default_value=0
world((.010,.018,.040),(.030,.042,.070),1.)
m=light('moon','SUN',(0,0,0),.5,(.45,.62,1),.02,target=(55,30,-45));sh('moon');D.objects.remove(m)
world((0,0,0),(0,0,0),0.)
for g,pw in enumerate((520,480,420,260,220)):
    pre=set(D.objects);L=fireset.firelights(g,pw)
    for o in L: o.location.z+=ZOFF
    if k=='a': # 山を照らす上の炎
        if g==4: L.append(light('big','POINT',(-20,-35,ZOFF+70),260000,(1,.36,.08),14))
    sh(f'f{g}')
    for o in L: D.objects.remove(o)
win.default_value=9.;sh('win')
s.render.film_transparent=True;sh('sil',16)
