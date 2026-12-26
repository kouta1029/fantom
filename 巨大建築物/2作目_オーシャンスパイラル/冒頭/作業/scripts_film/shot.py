# blender -b -P shot.py -- 区分 開始 終了 [出力先] [標本数] [縮小%] [刻み]   できているコマは飛ばす
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import seamesh as M,time,json,shutil
A=sys.argv[sys.argv.index('--')+1:];PART,F0,F1=A[0],int(A[1]),int(A[2]);OUT=(A[3] if len(A)>3 else 'seq/'+PART);SMP=int(A[4]) if len(A)>4 else 40;PC=int(A[5]) if len(A)>5 else 100;ST=int(A[6]) if len(A)>6 else 1
from path import cam,dusk,sub,FISH
S=reset()
def app(n):
    with bpy.data.libraries.load(SETS+n+'.blend') as (a,b):b.collections=list(a.collections);b.worlds=list(a.worlds)
    for c in b.collections:
        if not any(c.name in p.children for p in bpy.data.collections):S.collection.children.link(c)
    return b
NEED=('海面',) if PART=='dusk' else ('海面','球体_映画2','らせん_映画2') if F1<=372 else ('らせん_映画2','海底_映画2','海面') if F0>=324 else ('海面','球体_映画2','らせん_映画2','海底_映画2')
for n in NEED:app(n)
ob=bpy.data.objects;sea=ob['海面'];dome=ob['水の奥'];S.world=bpy.data.worlds['空_夕' if PART=='dusk' else '空_昼']
if PART=='dusk':
    sea.data.materials[0]=bpy.data.materials['海面_夕']
    for o in ob:
        if o.type=='LIGHT':o.hide_render='昼' in o.name
c=bpy.data.cameras.new('カメラ');CO=ob.new('カメラ',c);S.collection.objects.link(CO);S.camera=CO;c.clip_start=.12;c.clip_end=30000;c.sensor_width=36
hl=light(S.collection,(0,0,0),0,(.72,.90,1.),8,900);h2=light(S.collection,(0,0,0),0,(.70,.90,1.),2,200)
for l_,ks in((hl,('らせん','海底')),(h2,('潜水艇',))):
    q_=bpy.data.collections.new('照らす相手')
    for k_ in ks:
        if k_ in bpy.data.collections:q_.children.link(bpy.data.collections[k_])
    l_.light_linking.receiver_collection=q_
S.render.engine='BLENDER_EEVEE';S.render.resolution_x,S.render.resolution_y=1920,1080;S.render.resolution_percentage=PC;S.eevee.taa_render_samples=SMP;S.eevee.use_shadows=True;S.eevee.shadow_pool_size='512';S.eevee.shadow_ray_count=1;S.eevee.shadow_step_count=4;S.eevee.use_raytracing=False;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.use_persistent_data=True
im=S.render.image_settings;im.file_format='JPEG';im.quality=97;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.3;S.eevee.motion_blur_steps=2;S.eevee.motion_blur_max=48;SL=[(o,o.data.energy) for o in ob if o.type=='LIGHT' and o.name.startswith('太陽')];WB=S.world.node_tree.nodes['Background'].inputs[1];WS=WB.default_value
def nodes(n):return [x.outputs[0] for m in bpy.data.materials if m.node_tree for x in m.node_tree.nodes if x.name.startswith(n)]
TM,ON,OF=nodes('時刻'),[x.outputs[0] for m in bpy.data.materials if m.node_tree and not any(y.name.startswith('消灯') for y in m.node_tree.nodes) for x in m.node_tree.nodes if x.name.startswith('点灯')],nodes('消灯');LB=[(o,o.data.energy*1.35,o['消える順']) for o in ob if o.type=='LIGHT' and '消える順' in o]
for o,_,_ in LB:o.data.use_shadow=(o.location-Vector(cam(22)[0])).length<520;o.data.cutoff_distance=420
EN={k:[o for o in bpy.data.collections[k].objects] for k in('球体','展望室','潜水艇','魚','らせん','海底') if k in bpy.data.collections}
W=M.waves();os.makedirs(OUT,exist_ok=True);from mathutils import Matrix
CO.rotation_mode='QUATERNION'
def pose(f):                               # 前後のコマも打って、動きのぶれを正しく出す
    CO.animation_data_clear();c.animation_data_clear();pq=None
    for j in(f-1,f,f+1):
        p,q,roll,lens=(dusk if PART=='dusk' else cam)(max(-1,j/24));k=((Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_quaternion()
        if pq and pq.dot(k)<0:k.negate()
        pq=k;CO.location=p;CO.rotation_quaternion=k;c.lens=lens;CO.keyframe_insert('location',frame=j);CO.keyframe_insert('rotation_quaternion',frame=j);c.keyframe_insert('lens',frame=j)
FL=[int(x) for x in os.environ['FL'].split()] if os.environ.get('FL') else range(F0,F1,ST)
MK=nodes('濁り')
for f in FL:
    fn=f'{OUT}/{f:04d}.jpg'
    if os.path.exists(fn) and os.path.getsize(fn)>5000:continue
    if shutil.disk_usage('C:/').free<1.15e9:print('STOP 空き容量不足',flush=True);sys.exit(3)
    t0=time.time();t=f/24;p,q,roll,lens=(dusk if PART=='dusk' else cam)(t)
    pose(f)
    e=(Vector(q)-Vector(p)).to_track_quat('-Z','Y')
    under=p[2]<0 and PART!='dusk';dome.hide_render=not under;dome.location=p;near=p[2]>-420;sea.hide_render=not near
    if near:
        v,J=M.surface(p[0],p[1],t+7,W);sea.data.vertices.foreach_set('co',v.ravel());sea.data.attributes['foam'].data.foreach_set('value',J);sea.data.update()
    for x in TM:x.default_value=t+7
    for x in MK:x.default_value=1.-min(1,max(0,(t-22.2)/2.1))
    if PART!='dusk':
        off=-1. if t<22.1 else (t-22.1)/2.35;
        for x in OF:x.default_value=off
        for x in ON:x.default_value=1. if t<22.35 else 0.
        for o,e0,k in LB:o.data.energy=e0 if k>off else 0.;o.hide_render=not(k>off and p[2]<-2300)
        for k,(a,b) in {'球体':(3.0,13.5),'展望室':(3.,12.),'潜水艇':(3.0,13.1),'魚':(3.,12.),'らせん':(6.,99),'海底':(15.5,99)}.items():
            for o in EN.get(k,[]):
                if o.type!='LIGHT' or '消える順' not in o:o.hide_render=not(a<t<b)
        h2.location=(p[0],p[1],p[2]+4);h2.data.energy=16.*max(14.,(12.95-t)*190.)**2 if 11.4<t<13.2 else 0.;hl.location=(p[0],p[1],p[2]+10);hl.hide_render=False;hl.data.energy=0 if t<9 else (1.1e6*min(1,(t-9)/2)+6.5e6*min(1,max(0,t-11.3)/1.4))*(1+1.6*math.exp(-((t-14.9)/.9)**2))*(1 if t<15.8 else max(0,1-(t-15.8)/1.6))
    if PART!='dusk' and 9<t<12:hl.data.energy*=min(1,__import__('path').near(t)/125)**1.7      # 管のすぐ横では照明を弱め、白く飛ばさない
    for o,e0 in SL:o.data.energy=e0*(math.exp(p[2]/260)*1.25 if under else 1)
    rt=ob.get('艇')
    if rt:rt.rotation_mode='QUATERNION';rt.animation_data_clear()
    for j in ((f-1,f,f+1) if rt else ()):sq,sd=sub(j/24);rt.location=sq;rt.rotation_quaternion=Vector(sd).to_track_quat('X','Z');rt.keyframe_insert('location',frame=j);rt.keyframe_insert('rotation_quaternion',frame=j)
    for o in EN.get('魚',[]):                      # 殻の近くを回る群れ
        a=o['a']+t*.55*o['v'];rr=13+6*max(-1.6,min(1.6,o['r']));o.location=(FISH[0]+rr*math.cos(a)*.7,FISH[1]+rr*math.sin(a)*.7,FISH[2]+4.6*o['h']+6*math.sin(a*2+o['a']));o.rotation_euler=(0,.15*math.cos(a*2),a+pi/2+.12*math.sin(t*9+o['a']*7))
    WB.default_value=WS*(math.exp(-(p[2]/250)**2)*.30 if under else 1)
    S.render.motion_blur_shutter=float(__import__('numpy').interp(t,[2.2,2.55,2.95,3.3,6.,7.6,10.6,11.6,17.5,19],[.14,.045,.045,.30,.26,.10,.10,.20,.20,.30]))
    S.frame_set(f);S.render.filepath=HERE+'/'+fn[:-4]+'.tmp.jpg' if not os.path.isabs(fn) else fn[:-4]+'.tmp.jpg';bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,fn);print('FRAME',f,round(time.time()-t0,2),flush=True)
