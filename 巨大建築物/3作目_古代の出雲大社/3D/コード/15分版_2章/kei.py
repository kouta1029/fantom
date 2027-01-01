"""第2章の、境内の新しい絵。P:発掘のひもと杭 / D:拝殿を上から / Q:真上の石畳。 kei.py 秒数の上限 スレッド 場面… | t=場面:秒"""
import sys,os,time,json; T0=time.time(); ARG=sys.argv[:]; os.chdir('/root/iz1'); sys.path[:0]=['/root/iz1']; sys.argv=['x','1','1']
from keys1 import *
exec(open('/root/iz2/actors.py').read().replace('from pit import *',''))
te=[a[2:] for a in ARG[3:] if a[:2]=='t=']; CS=[a.split(':')[0] for a in te] or ARG[3:]
LEN={'P':138,'D':216,'Q':1}
PR=[]
if 'P' in CS:
    n0=set(bpy.data.objects); pp=[person('stand'),person('shovel')]; pp[0].location=(3.4,-39.6,0); pp[0].rotation_euler=(0,0,math.radians(35)); pp[1].location=(-1.8,-38.6,0); pp[1].rotation_euler=(0,0,math.radians(-40))
    st=B('測量の杭',flat('測量の杭','#C9AE7E',.8,0,20,.3)); sr=B('測量の糸',flat('測量の糸','#F2EEDF',.7)); C=[(-4.4,-47.2),(4.4,-47.2),(4.4,-37.4),(-4.4,-37.4)]
    for x,y in C+[(0,-47.2),(4.4,-42.3),(-4.4,-42.3)]: st.box((x,y,.30),(.055,.055,.80),rz=.3)
    for (a,b),(c_,d) in zip(C,C[1:]+C[:1]): sr.log((a,b,.55),(c_,d,.55),.009,.009,6,1)
    for y in(-42.3,): sr.log((-4.4,y,.55),(4.4,y,.55),.007,.007,6,1)
    st.done(); sr.done(); PR=[o for o in bpy.data.objects if o not in n0]
def cam2(k,u):
    e=u/(LEN[k]/24)
    if k=='P': return cams.lerp((-5.6,-50.6,.86),(-4.5,-51.0,1.05),e),cams.lerp((.9,-41.,.75),(1.2,-41.,.95),e),24.
    if k=='D': h=cams.ss(-.3,6.5,u); return cams.lerp((-21.,-101.,15.),(-13.,-90.,25.),h),cams.lerp((.8,-62.,5.),(.8,-64.,1.5),h),30.
def setu(k,u):
    if k=='Q': co.location=(3.2,-43.+3.05,22.2); co.rotation_euler=(0,0,0); cd.lens=30; p=co.location
    else: p,q,l=cam2(k,u); co.location=p; co.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler(); cd.lens=l
    red_=[o for o in bpy.data.objects if o.name.startswith(('赤','red'))]; [setattr(o,'hide_render',k!='Q') for o in red_]
    setfog(p,tm=u,den=.0062 if k!='Q' else 0.,hh=6.,base=.0001 if k!='Q' else 0.,glow=1.15 if k!='Q' else 0.,nz=.9,zb=0.); bpy.context.view_layer.update()
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=p[i]
print('赤',[o.name for o in bpy.data.objects if '赤' in o.name or 'red' in o.name],flush=True)
setup(640 if te else 1280,360 if te else 720,int(ARG[2])); S.render.image_settings.color_depth='16'
def shoot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)
if te:
    for a in te: k,u=a.split(':'); setu(k,float(u)); shoot(f'/root/iz7/o/{k}{u}.exr')
else:
    for k in CS:
        for f in sorted(set(list(range(0,LEN[k],{'P':8,'D':12}.get(k,6)))+[LEN[k]-1])):
            p=f'/root/iz7/k/{k}{f:04d}.exr'
            if os.path.exists(p): continue
            if time.time()-T0>float(ARG[1]): break
            setu(k,f/24); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(p[:-3]+'json','w')); shoot(p)
