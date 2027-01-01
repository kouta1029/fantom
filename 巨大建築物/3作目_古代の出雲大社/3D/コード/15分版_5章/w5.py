"""5章の神殿の世界。 w5.py 種類 秒数の上限 スレッド [逆|t=秒…]
 夕:段の下から見上げる(5-15) / 登:切らずに登る(5-16) / 外:夕日の神殿(5-17) / 綱:段の上で綱を引く(5-10) / 組1〜4:組み上がる途中(5-14)"""
import sys,os,time,math,json,random; T0=time.time(); MODE,LIM,THR=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); OPT=sys.argv[4:]; TS=[float(a[2:]) for a in OPT if a.startswith('t=')]
src=open('/root/iz/scene.py').read()
def sub(a,b):
    global src; assert a in src,a[:50]; src=src.replace(a,b,1)
if MODE[0] in '組外綱':
    sub("# ---- 地面、山、海 ----","R=random.Random(11)\n# ---- 地面、山、海 ----"); sub("def clear(x,y): return","def clear(x,y): return (-70<x<34 and -140<y<16) or")
if MODE[0]=='組':
    k=int(MODE[1])
    sub("for b_ in(bx,by,bz,ir): b_.done()\nprint","""def cutz(b,f):
    keep=[q for q in b.f if f([b.v[i] for i in q])]; sm=[s for q,s in zip(b.f,b.sm) if f([b.v[i] for i in q])]; b.f=keep; b.sm=sm
_k=%d
_top=lambda v:max(p[2] for p in v)
_st=lambda v:min(p[1] for p in v)<-9.9
for b_ in(bx,by,bz,ir):
    cutz(b_,lambda v:not _st(v) if _k==1 else True)
    if _k==1: cutz(b_,lambda v:_top(v)<FL-.6 if b_ in(bz,ir) else _top(v)<20.2)
    if _k==2: cutz(b_,lambda v:_top(v)<FL+1.6)
    if _k==3: cutz(b_,lambda v:_top(v)<FL+WH+7.3)
for b_ in(bx,by,bz,ir): b_.done()
print"""%k)
if MODE=='綱':      # まだ階段と柱だけ。本殿は建っていない
    sub("for b_ in(bx,by,bz,ir): b_.done()\nprint","""for b_ in(bx,by,bz,ir):
    k_=[(q,s) for q,s in zip(b_.f,b_.sm) if min(b_.v[i][1] for i in q)<-9.9 and max(b_.v[i][1] for i in q)<-7.5 and max(b_.v[i][2] for i in q)<FL+2.2]; b_.f=[q for q,_ in k_]; b_.sm=[s for _,s in k_]
for x,y,z in((-6.2,-1.,29.),(6.2,-1.,29.),(-6.2,6.,29.)): bz.log((x,y,-1),(x,y,z),1.45,1.36,34,16)
bz.log((0,3.,-1),(0,8.5,FL+13.4),1.45,1.2,34,18); d_=(8.5-3.)/(FL+14.4)
for z in(FL+12.2,FL+12.5,FL+12.8): ir.log((0,3+d_*(z+1),z),(0,3+d_*(z+1.2),z+.2),1.40,1.40,30,1,0)
for b_ in(bx,by,bz,ir): b_.done()
print""")
exec(src)
for m_ in('den','base','glow'): g.nodes[m_].outputs[0].default_value=0.
if (MODE[0]=='組' and int(MODE[1])<4) or MODE=='綱':
    ob_=bpy.data.objects['屋根']; ob_.hide_render=True
def aim(p,q,lens,roll=0.): p,q=V(p),V(q); co.location=p; co.rotation_euler=((q-p).to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),roll)).to_euler(); cd.lens=lens
def sund(p,e,col,ang=1.2): so.rotation_euler=V(p).to_track_quat('Z','Y').to_euler(); sl_.energy=e; sl_.color=lin(col)[:3]; sl_.angle=math.radians(ang)
def amb(col,e):
    l=w.node_tree.links; [l.remove(k) for k in list(bg.inputs[0].links)]; bg.inputs[0].default_value=lin(col); bg.inputs[1].default_value=e
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a)))); mix=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b))
S.render.film_transparent=True; big_=MODE[0] in '組'; S.render.resolution_x,S.render.resolution_y=(640,360) if TS else (1600,900) if big_ else (1280,720); c.samples=16 if big_ else 7; c.adaptive_threshold=0; S.view_layers[0].use_pass_z=True; S.render.threads_mode='FIXED'; S.render.threads=THR
try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'
SUNW=(-.94,-.16,.115) if MODE in('登','夕') else (-.80,-.50,.14)
sund(SUNW,5.2,'#FFA25C',1.0); amb('#98A2BE',1.25)
LEN={'夕':150,'登':696,'外':110,'綱':156}; STEP={'夕':6,'登':4,'外':10,'綱':10}
if MODE in('綱','外'):
    act=open('/root/iz2/actors.py').read(); a=act.index('def fuse'); b=act.index('def cloth'); exec(act[a:b]); wd=open('/root/iz5/world.py').read(); a=wd.index("    CL=[flat('麻'"); b=wd.index("    PP=[puller"); exec('\n'.join(q[4:] for q in wd[a:b].split('\n')))
    if MODE=='綱':
        PP=[puller(k) for k in range(4)]; dg=bpy.context.evaluated_depsgraph_get(); ME=[[bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in p] for p in PP]; q=random.Random(3)
        for p in PP:
            for o in p: o.hide_render=True
        for lane in(-1.35,.0,1.35):
            for j in range(15):
                y=-40-j*2.5+q.uniform(-.3,.3); e_=bpy.data.objects.new('組',None); S.collection.objects.link(e_); e_.location=(lane+(.2 if j%2 else -.2),y,deckz(y)+.02); e_.rotation_euler=(0,0,-math.pi/2+q.uniform(-.1,.1)); s_=q.uniform(.95,1.05); e_.scale=(s_,)*3
                for m_ in ME[q.randrange(4)]: o=bpy.data.objects.new('人',m_); S.collection.objects.link(o); o.parent=e_
            rb=B('綱',flat('綱','#B79A66',.9)); rb.log((lane,-80,deckz(-80)+1.05),(lane,-36,deckz(-36)+1.05),.035,.035,8,1,0); rb.log((lane,-36,deckz(-36)+1.05),(lane*.5,6.9,FL+12.5),.035,.035,8,1,0); rb.done()
    else:
        E=[]; 
        for x,y in((.3,-13.),(-.9,-40.),(.8,-41.5),(.2,-72.)): o=fuse('人',[((x,y,deckz(y)+.1),(x,y,deckz(y)+1.35),.24,.20)],.05,CL[0],1,[((x,y,deckz(y)+1.62),(.12,.12,.14))])
def climb(u):
    """0〜3秒:踏み出す 3〜18:登る 18〜:着いて、西の海へ向き直る"""
    k=ss(-1.5,20.5,u); k=.30*ss(0,21,u)+.70*(ss(.5,19.5,u)); y=-122+(122-10.2)*k; z=deckz(y)+1.58; st=.030*math.sin(u*7.2)*(1-ss(18.5,20.5,u)); sw=.035*math.sin(u*3.6)*(1-ss(18.5,20.5,u)); p=(sw-.15,y,z+st)
    if u>19.5: t=ss(19.,24.,u); p=mix(p,(-8.0,-7.4,FL+1.72),t)
    d0=V((0,1,.20)); up=ss(2.5,7.,u)*(1-ss(13.,18.,u)); d0=V((.02*math.sin(u*.8),1,.12+.10*up))
    lk=ss(7.2,9.4,u)*(1-ss(11.6,13.8,u)); a=math.radians(58)*lk+math.radians(104)*ss(19.8,24.2,u); d=V((d0.x*math.cos(a)-d0.y*math.sin(a),d0.x*math.sin(a)+d0.y*math.cos(a),d0.z-.16*lk-.20*ss(19.8,24.2,u))); return p,d,24
def pose(u):
    if MODE=='登': p,d,l=climb(u); aim(p,V(p)+d*10,l)
    if MODE=='夕': e=ss(-.6,6.8,u); aim(mix((1.7,-126.5,.9),(-.15,-122.,1.58),e),mix((-.6,-60,21.),(0,-60,16.),e),mix((21,),(24,),e)[0])
    if MODE=='外': e=ss(-1,5.6,u); aim(mix((-94,-108,27.),(-86,-116,31.),e),(3,-38,22.),30)
    if MODE=='綱': e=ss(-1,7.4,u); aim(mix((5.6,-86,deckz(-86)+2.2),(5.2,-78,deckz(-78)+3.6),e),mix((-1.2,-46,17.),(-1.,-30,26.),e),25)
    if MODE[0]=='組': aim((-92,-105,24.),(2,-32,21.),29); sund(((.6,-.7,.42),(-.5,-.75,.5),(-.75,-.5,.30),(-.80,-.50,.14))[int(MODE[1])-1],(4.2,4.8,4.6,5.2)[int(MODE[1])-1],('#FFE9D0','#FFF3E0','#FFCB8C','#FFA25C')[int(MODE[1])-1])
def shoot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)
ID={'夕':'X','登':'N','外':'Y','綱':'R'}
if TS:
    for t in TS: pose(t); bpy.context.view_layer.update(); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(f'o/{ID.get(MODE,MODE)}_{t}.json','w')); shoot(f'o/{ID.get(MODE,MODE)}_{t}.exr')
elif MODE[0]=='組': os.path.exists(f'r/{MODE}.exr') or (pose(0),bpy.context.view_layer.update(),json.dump([[list(r) for r in co.matrix_world],cd.lens],open('r/組.json','w')),shoot(f'r/{MODE}.exr'))
else:
    n=LEN[MODE]; fs=sorted(set(range(0,n,STEP[MODE]))|{n-1}); fs=fs[::-1] if '逆' in OPT else fs
    X_=[int(o[1:]) for o in OPT if o[0]=='足']; ad=[f for f in sorted(set(range(194,322,4))|{122,138,182,490,494,498,502,506,534,538,542,546,554}|{120+0*i for i in ()}) if f not in fs]; fs=ad[X_[0]::3] if X_ else fs
    for f in fs:
        p=f'k/{ID[MODE]}{f:04d}.exr'
        if os.path.exists(p): continue
        if time.time()-T0>LIM: break
        pose(f/24); bpy.context.view_layer.update(); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(p[:-3]+'json','w')); shoot(p)
