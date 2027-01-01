"""第1章の新しい絵。本殿の足元から、屋根、背後の山へ。 hon.py 秒数の上限 スレッド [t=秒…]"""
import sys,os,time,json; T0=time.time(); ARG=sys.argv[:]; os.chdir('/root/iz1'); sys.path[:0]=['/root/iz1']; sys.argv=['x','1','1']
from keys1 import *
act=open('/root/iz2/actors.py').read().replace('from pit import *',''); exec(act)
P=person('stand'); [setattr(o,'hide_render',True) for o in P.children if o.name.startswith(('ヘルメット','つば'))]
HY=12.; T1=3.75; T2=4.75
P.location=(10.4,HY-8.6,.9); P.rotation_euler=(0,0,math.radians(-150))
def cam2(u):
    if u<T1: e=u/T1; e=e*.55+.45*cams.ss(0,1,e); p=cams.lerp((14.4,-2.2,1.9),(13.7,-2.9,2.9),e); q=cams.lerp((1.6,14.,6.6),(.6,14.,11.6),e); return p,q,20.
    v=u-T1; e=cams.ss(-.5,T2+.6,v); p=cams.lerp((-24.,HY-46.,17.),(-20.,HY-50.,36.),e); q=cams.lerp((0,HY,18.),(1.,HY+40.,27.),e); return p,q,30.
_o=os.environ.get("ALT")
if _o:
    A_=eval(_o); cam2=lambda u:A_[int(u)]
def setu(u):
    p,q,l=cam2(u); co.location=p; co.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler(); cd.lens=l; setfog(p,tm=u,den=.0062,hh=6.,base=.00010,glow=1.15,nz=.9,zb=0.); bpy.context.view_layer.update()
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=p[i]
FR=[f for a,b in((0,90),(90,204)) for f in sorted(set(list(range(a,b,6))+[b-1]))]
te=[float(a[2:]) for a in ARG[3:]]; setup(640 if te else 1280,360 if te else 720,int(ARG[2])); S.render.image_settings.color_depth='16'
def shoot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)
D='/root/iz6/'
if te:
    for u in te: setu(u); shoot(D+f'o/h{u}.exr')
else:
    for f in FR:
        p=D+f'k/H{f:04d}.exr'
        if os.path.exists(p): continue
        if time.time()-T0>float(ARG[1]): break
        setu(f/24); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(p[:-3]+'json','w')); shoot(p)
