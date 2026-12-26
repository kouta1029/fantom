import bpy,math,sys,random
from mathutils import Vector
name,mode=sys.argv[sys.argv.index('--')+1:][:2]
OUT=__file__.replace('\\','/').rsplit('/',2)[0]+'/seq/'+name+'/';PL=OUT.rsplit('/',3)[0]+'/plates/'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(7);pi=math.pi
def mat(n,c,r=.5,m=0,noise=.4,em=0,sc=3,alpha=1):
    x=bpy.data.materials.new(n);x.use_nodes=True;nt=x.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
    if noise:
        no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=sc;no.inputs['Detail'].default_value=8
        mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=noise;mx.inputs[1].default_value=(*c,1);nt.links.new(no.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],b.inputs['Base Color'])
    return x
P=mat('panel',(.62,.63,.64),.5,.3);M=mat('memb',(.82,.80,.75),.8);D=mat('dark',(.10,.108,.125),.5,.2);R=mat('rad',(.78,.79,.81),.45,.1);G=mat('gold',(.75,.48,.16),.35,.8);SO=mat('solar',(.07,.13,.36),.35,.2);CB=mat('cnt',(.018,.018,.02),.38,.5,.2);ST=mat('steel',(.55,.56,.58),.3,1)
def link(o,p=None,m=None,bev=0,smooth=0):
    if m:o.data.materials.clear();o.data.materials.append(m)
    if p:o.parent=p
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
    if smooth:
        for f in o.data.polygons:f.use_smooth=True
    return o
def emp(n='e',p=None,loc=(0,0,0)):
    o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.location=loc;o.parent=p;return o
def box(x,y,z,a,b,c,m,p=None,bev=.02,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot);o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,rotation=False);return link(o,p,m,bev)
def cyl(x,y,z,r,h,m,p=None,bev=.02,v=48,rot=(0,0,0),r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z),rotation=rot);return link(bpy.context.object,p,m,bev,v>12)
def sph(x,y,z,r,m,p=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r,location=(x,y,z));return link(bpy.context.object,p,m,0,1)
def rod(a,b,r,m,p=None,v=10):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return link(o,p,m,0,1)
def sun(e,rx,rz,c=(1,1,1),ang=.01):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.color=c;l.angle=ang;o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(rx),0,math.radians(rz));S.collection.objects.link(o);return o
def area(loc,to,e,size,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
def world(c):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*c,1)
def cam(a,to,lens,b=None,to2=None,N=120,dof=None,fs=2):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;c.lens=lens;c.clip_end=5000;c.clip_start=.01
    def k(p,q,f):o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    k(a,to,1)
    if b:k(b,to2 or to,N)
    if dof:c.dof.use_dof=True;c.dof.focus_distance=dof;c.dof.aperture_fstop=fs
    lin(o);return o
def fcs(o):
    a=o.animation_data.action
    return a.layers[0].strips[0].channelbags[0].fcurves if hasattr(a,'layers') and len(a.layers) else a.fcurves
def lin(o):
    if o.animation_data:
        for f in fcs(o):
            for k in f.keyframe_points:k.interpolation='LINEAR'
def key(o,attr,vals,linear=False):
    for f,v in vals:setattr(o,attr,v);o.keyframe_insert(attr,frame=f)
    if linear:lin(o)
NEW=('cabin1','cabinb','cabin2','cabin3','yarn','snap','pillar','cargo','down','ascend')
def go(N,w=1920,h=1080,alpha=True,samples=24,blur=False):
    if name in NEW:                          # 形を確定してから描く(毎コマの再計算を避ける)
        dg=bpy.context.evaluated_depsgraph_get();L_=[(o,bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)) for o in S.objects if o.type in('MESH','CURVE') and (o.modifiers or o.type=='CURVE')]
        for o,m in L_:
            if o.type=='CURVE':
                q=bpy.data.objects.new(o.name,m);S.collection.objects.link(q);q.parent=o.parent;q.matrix_local=o.matrix_local;bpy.data.objects.remove(o)
            else:o.modifiers.clear();o.data=m
        for o in [o for o in S.objects if o.hide_render]:bpy.data.objects.remove(o)
        G_={}
        for o in S.objects:                  # 動かない部品を材質ごとにまとめる
            if o.type=='MESH' and not o.animation_data:G_.setdefault((o.parent,o.active_material),[]).append(o)
        for k,v in G_.items():
            if len(v)>1:
                with bpy.context.temp_override(active_object=v[0],object=v[0],selected_objects=v,selected_editable_objects=v):bpy.ops.object.join()
    S.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in S.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    S.render.film_transparent=alpha;S.render.resolution_x=w;S.render.resolution_y=h;S.eevee.taa_render_samples=samples;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.render.use_motion_blur=blur
    im=S.render.image_settings;im.file_format='PNG' if alpha else 'JPEG';im.color_mode='RGBA' if alpha else 'RGB';im.quality=93;im.compression=15
    if mode=='still':S.frame_set(max(1,int(N*.6)));S.render.filepath=OUT+'../test_'+name;S.render.resolution_percentage=50;bpy.ops.render.render(write_still=True)
    else:
        import os
        a,b=1,N
        if '-' in mode:a,b=map(int,mode.split('-'))
        S.frame_start=a;S.frame_end=min(b,N);S.render.filepath=OUT;bpy.ops.render.render(animation=True)
def earthball():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=1);o=link(bpy.context.object,None,None,0,1)
    x=bpy.data.materials.new('e');x.use_nodes=True;nt=x.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links.new;nn=nt.nodes.new;o.data.materials.append(x)
    im=nn('ShaderNodeTexImage');im.image=bpy.data.images.load(PL+'map.png');im.image.colorspace_settings.name='Non-Color'
    tc=nn('ShaderNodeTexCoord');L(tc.outputs['UV'],im.inputs[0])
    n1=nn('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=3.5;n1.inputs['Detail'].default_value=12;L(tc.outputs['Object'],n1.inputs[0])
    lr=nn('ShaderNodeValToRGB');e=lr.color_ramp.elements;e[0].position=.36;e[0].color=(.035,.075,.025,1);e[1].position=.66;e[1].color=(.36,.27,.15,1);q=e.new(.5);q.color=(.09,.12,.045,1);L(n1.outputs[0],lr.inputs[0])
    mx=nn('ShaderNodeMixRGB');mx.inputs[1].default_value=(.004,.022,.062,1);L(im.outputs[0],mx.inputs[0]);L(lr.outputs[0],mx.inputs[2])
    mp=nn('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,2.3);L(tc.outputs['Object'],mp.inputs[0])
    nw=nn('ShaderNodeTexNoise');nw.inputs['Scale'].default_value=2.0;nw.inputs['Detail'].default_value=5;L(mp.outputs[0],nw.inputs[0])
    ad=nn('ShaderNodeMixRGB');ad.blend_type='ADD';ad.inputs[0].default_value=.55;L(mp.outputs[0],ad.inputs[1]);L(nw.outputs[1],ad.inputs[2])
    cl=nn('ShaderNodeTexNoise');cl.inputs['Scale'].default_value=3.3;cl.inputs['Detail'].default_value=15;cl.inputs['Roughness'].default_value=.62;L(ad.outputs[0],cl.inputs[0])
    cr=nn('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.50;e[0].color=(0,0,0,1);e[1].position=.70;e[1].color=(.95,.95,.95,1);L(cl.outputs[0],cr.inputs[0])
    m2=nn('ShaderNodeMixRGB');m2.inputs[2].default_value=(.82,.85,.88,1);L(cr.outputs[0],m2.inputs[0]);L(mx.outputs[0],m2.inputs[1])
    fr=nn('ShaderNodeLayerWeight');fr.inputs[0].default_value=.35;pw=nn('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.6;L(fr.outputs['Facing'],pw.inputs[0])
    m3=nn('ShaderNodeMixRGB');m3.inputs[2].default_value=(.25,.50,.95,1);L(pw.outputs[0],m3.inputs[0]);L(m2.outputs[0],m3.inputs[1]);L(m3.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.75
    # 赤道・太平洋(東経170度付近)を正面に。map.pngは太平洋中心
    o.rotation_euler=(0,0,math.radians(-90))
    return o
def station(p):                       # 第1章の静止軌道ステーションと同じ形
    st=random.getstate();random.seed(4);Dk=mat('sd',(.07,.075,.085),.6,.3)
    def hx(x,y,z,r,h,m,v=6):cyl(x,y,z,r,h,m,p,.02,v)
    def mod(x,y,z,r,h):
        hx(x,y,z,r*.93,h,Dk)
        for k in range(6):
            a=math.radians(30+60*k);d=r*math.cos(pi/6)*.97
            for j in range(3):box(x+d*math.cos(a),y+d*math.sin(a),z-h/2+h*(j+.5)/3,.07,r*.93,h/3*.93,M if (j==1 and k%2==0) else P,p,.01,(0,0,a))
        for q in(1,-1):hx(x,y,z+q*h/2,r*.98,.1,P);hx(x,y,z+q*(h/2+.09),r*.55,.12,M if q>0 else Dk)
    mod(0,0,0,1.05,3.4)
    for k in range(6):a=math.radians(60*k+30);mod(2*math.cos(a),2*math.sin(a),.25*(-1)**k,1.,2.1);hx(1.1*math.cos(a),1.1*math.sin(a),0,.25,.4,Dk,12)
    for q in(1,-1):hx(0,0,q*2,.62,.7,P);hx(0,0,q*2.5,.36,.5,Dk,16);hx(0,0,q*2.85,.2,.35,P,16)
    for a in(20,200):
        a=math.radians(a)
        for j in range(3):d=3.7+j*.82;box(d*math.cos(a),d*math.sin(a),0,.76,.04,1.5,R,p,.01,(0,0,a))
        box(3.9*math.cos(a),3.9*math.sin(a),0,2.6,.07,.07,Dk,p,.01,(0,0,a))
    for i in range(70):
        k=random.randrange(6);a=math.radians(60*k+30);t=random.uniform(0,6.28);box(2*math.cos(a)+.8*math.cos(t),2*math.sin(a)+.8*math.sin(t),random.choice((1,-1))*1.2+.25*(-1)**k,random.uniform(.08,.22),random.uniform(.08,.2),random.uniform(.08,.25),random.choice((P,Dk,R)),p,.01,(0,0,t))
    random.setstate(st)
def endring(p):                       # 先端の重り。半径1の輪と中央の塔
    C_=mat('cream',(.66,.60,.50),.6,.1,.45);n=16
    for k in range(n):
        a=2*pi*(k+.5)/n;w=2*math.tan(pi/n);x,y=math.cos(a),math.sin(a);e=(0,0,a)
        box(x*.94,y*.94,0,.15,w*.93,.13,C_,p,.02,e);box(x*.94,y*.94,0,.12,w*1.0,.10,D,p,.01,e);box(x*1.018,y*1.018,0,.02,w*.8,.05,M,p,.004,e)
        for q in(-.25,.25):box(x*.94-y*q*w,y*.94+x*q*w,.072,.09,w*.36,.02,P if k%2 else M,p,.004,e)
        for q in(-.3,0,.3):box(x*1.03-y*q*w,y*1.03+x*q*w,0,.012,w*.12,.022,LT,p,0,e)
    for k in range(4):
        a=pi/2*k+.4
        for z,q in((.045,-.03),(.045,.03),(-.045,0)):rod((.2*math.cos(a)-q*math.sin(a),.2*math.sin(a)+q*math.cos(a),z),(.88*math.cos(a)-q*math.sin(a),.88*math.sin(a)+q*math.cos(a),z*.7),.009,C_,p)
        for j in range(7):r=.26+j*.09;box(r*math.cos(a),r*math.sin(a),0,.012,.07,.085,D,p,.002,(0,0,a))
    cyl(0,0,.10,.20,.30,C_,p,.015,8);cyl(0,0,.28,.23,.07,M,p,.012,8);cyl(0,0,.34,.14,.07,C_,p,.01,8);cyl(0,0,.40,.04,.08,D,p,.004,16);cyl(0,0,-.09,.22,.09,P,p,.01,8);cyl(0,0,-.24,.14,.24,C_,p,.01,12,r2=.17);cyl(0,0,-.42,.10,.14,D,p,.01,12);cyl(0,0,-.52,.05,.12,ST,p,.005,16)
    for k in range(8):
        a=pi/4*k+pi/8
        for z in(.04,.10,.16):box(.188*math.cos(a),.188*math.sin(a),z,.008,.06,.022,LT if (k+int(z*50))%3 else D,p,0,(0,0,a))
def ribbon(p,h=60,w=.55,m=CB):return box(0,0,0,w,.02,h,m,p,0)
def climber(hot=False,arr=1):
    r=emp('root');ribbon(r,60,.55,mat('rb',(.34,.36,.38),.4,.3,.2))
    # 上下の駆動部
    for s in(1,-1):
        box(0,.62,s*2.55,1.7,.75,1.15,P,r,.07);box(0,-.62,s*2.55,1.7,.75,1.15,P,r,.07)
        for j in(-1,1):
            for q in(.36,-.36):cyl(0,.17*j,s*2.55+q,.15,1.0,D,r,.02,32,(0,pi/2,0))
        for a in(-1,1):
            box(a*.94,0,s*2.55,.14,1.9,.9,D,r,.03);box(a*.2,1.02,s*2.55,.5,.06,.7,D,r,.01);box(a*.45,-1.02,s*2.55,.35,.06,.5,M,r,.01)
    # 与圧部: ケーブルをはさむ八角の胴
    for a in(1,-1):
        for k in range(4):
            t=pi/8+(k-1.5)*pi/4
            pass
    n=10
    for k in range(n):
        t=2*pi*(k+.5)/n;x,y=1.65*math.cos(t),1.65*math.sin(t)
        for j in range(4):
            box(x,y,-1.35+j*.9,.14,1.0,.86,M if (j in(1,2) and k%2) else P,r,.03,(0,0,t))
            if j in(1,2) and k%2==0:box(x+.09*math.cos(t),y+.09*math.sin(t),-1.35+j*.9,.03,.5,.34,D,r,.03,(0,0,t))
    cyl(0,0,0,1.55,3.7,D,r,.02,10,(0,0,0))
    for s in(1,-1):cyl(0,0,s*1.93,1.72,.14,P,r,.03,10);cyl(0,0,s*2.02,1.2,.12,D,r,.02,20)
    # 放熱板と受電面
    H=mat('hot',(1,.10,.015),.6,0,.2,.01) if hot else R
    if hot:
        i=H.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];i.default_value=0;i.keyframe_insert('default_value',frame=1);i.default_value=1.5;i.keyframe_insert('default_value',frame=100)
    for a in(0,pi):
        c,s=math.cos(a),math.sin(a)
        box(2.1*c,0,0,1.0,.1,.1,D,r,.01)
        for j in range(3):box((2.95+j*1.02)*c,0,0,.95,.05,3.2,H,r,.01)
        for z in(-1.2,0,1.2):box(4.0*c,.05*1,z,3.1,.05,.05,D,r,0)
    cyl(0,0,-3.55,1.2,.12,D,r,.02,40);
    for k in range(8):
        t=2*pi*k/8;box(2.2*math.cos(t),2.2*math.sin(t),-3.75,1.9,1.45,.05,SO,r,.01,(0,.18,t))
        rod((.9*math.cos(t),.9*math.sin(t),-3.4),(2.6*math.cos(t),2.6*math.sin(t),-3.7),.04,D,r)
    for i in range(60):
        t=random.uniform(0,2*pi);z=random.uniform(-1.6,1.6);box(1.76*math.cos(t),1.76*math.sin(t),z,random.uniform(.05,.12),random.uniform(.05,.25),random.uniform(.05,.2),random.choice((P,D,R,G)),r,.008,(0,0,t))
    return r
def person(p=None,c=(.16,.21,.30),hair=(.02,.018,.016),pose='sit'):
    # 後ろ姿の人。単位m。原点は腰、+yが前
    J=mat('jk'+pose,c,.8,0,.15,0,6);K_=mat('sk'+pose,(.50,.33,.25),.6,0,.1);HA=mat('hr'+pose,hair,.75,0,.1);PT=mat('pt'+pose,(.07,.08,.10),.85,0,.1)
    r=emp('person',p);tor=emp('tor',r)
    def cap_(a,b,ra,m,q,rb=None):
        rb=rb or ra;a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=ra,radius2=rb,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();link(o,q,m,0,1)
        for x,rr in((a,ra),(b,rb)):sph(*x,rr,m,q)
    def ell(x,y,z,sx,sy,sz,m,q):o=sph(x,y,z,1,m,q);o.scale=(sx,sy,sz);return o
    ell(0,0,.06,.175,.12,.15,PT,tor);ell(0,.0,.24,.165,.115,.20,J,tor);ell(0,-.005,.40,.20,.12,.15,J,tor)
    cap_((-.15,0,.475),(.15,0,.475),.062,J,tor);cap_((0,0,.48),(0,.015,.60),.052,K_,tor)
    ell(0,.025,.695,.077,.097,.115,K_,tor);ell(0,.005,.715,.086,.100,.112,HA,tor)
    for a in(-1,1):ell(a*.080,.03,.685,.012,.022,.03,K_,tor)
    L={}
    for a in(-1,1):
        ua=emp('ua',tor,(a*.195,0,.465));cap_((0,0,0),(a*.02,0,-.27),.05,J,ua,.042);fa=emp('fa',ua,(a*.02,0,-.27));cap_((0,0,0),(0,0,-.23),.041,J,fa,.032);ell(0,0,-.29,.032,.022,.06,K_,fa)
        th=emp('th',r,(a*.095,0,0));cap_((0,0,0),(0,0,-.40),.08,PT,th,.058);sh=emp('sh',th,(0,0,-.40));cap_((0,0,0),(0,0,-.38),.055,PT,sh,.042);ell(0,.05,-.43,.045,.12,.04,D,sh);L[a]=(ua,fa,th,sh)
    return r,tor,L
def cabin(w=3.3,h=1.75,z=1.35,lit=1.,warm=.5):
    # 正面(y=3)に大きな窓。窓の外は透明のまま書き出す
    WL=mat('wall_',(.60,.62,.64),.55,0,.12);TR=mat('trim',(.09,.10,.12),.4,.4,.1);FL=mat('flr',(.13,.15,.18),.5,.1,.3,0,20);LT=mat('led',(1,.80,.55),.5,0,0,2.2*warm)
    def rbox(x,y,z_,a,b,c,m,rd):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z_));o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,rotation=False)
        bm=o.modifiers.new('b','BEVEL');bm.width=rd;bm.segments=10;bm.affect='EDGES';return link(o,None,m)
    def cut(o,c):
        q=o.modifiers.new('c','BOOLEAN');q.operation='DIFFERENCE';q.object=c;q.solver='EXACT';c.hide_render=True;c.display_type='WIRE'
    c1=rbox(0,3,z,w,2.0,h,None,.38)
    wl=box(0,3.2,1.4,9,.5,4.4,WL,None,0);cut(wl,c1);fr=rbox(0,2.94,z,w+.34,.20,h+.34,TR,.09);cut(fr,c1);fr2=rbox(0,3.40,z,w+.5,.10,h+.5,WL,.05);cut(fr2,c1)
    box(0,0,-.05,9,8,.1,FL,None,0);box(0,0,2.95,9,8,.1,WL,None,0)
    for a in(-1,1):
        box(a*3.3,0,1.4,.12,8,3.2,WL,None,0)
        for y in(-1.5,.2,1.9):box(a*3.2,y,1.4,.10,.05,3.0,TR,None,.01);box(a*3.18,y-.8,1.75,.08,1.1,.75,TR,None,.05)
        box(a*2.55,2.90,1.35,.035,.03,1.7,LT,None,.01)
    for x in(-1.5,1.5):box(x,.4,2.89,.06,6,.02,LT,None,0)
    for x in(-2.6,-1.3,0,1.3,2.6):box(x,2.92,.18,1.1,.05,.24,TR,None,.02)
    cyl(0,2.62,.98-.42,.028,4.6,ST,None,0,20,(0,pi/2,0))
    for x in(-2.1,-.7,.7,2.1):rod((x,2.62,.56),(x,2.95,.50),.018,ST)
def seat(x,y,p=None):
    A=mat('seat',(.20,.235,.28),.75,0,.15,0,14);B_=mat('seat2',(.62,.63,.64),.45,0,.1);g=emp('seat',p,(x,y,0))
    box(0,0,.42,.56,.56,.16,A,g,.06);box(0,-.30,.80,.54,.15,.78,A,g,.07,(.13,0,0));box(0,-.365,.80,.58,.07,.82,B_,g,.03,(.13,0,0));box(0,-.36,1.23,.30,.11,.20,A,g,.05,(.13,0,0))
    for a in(-1,1):box(a*.33,.0,.62,.07,.46,.06,B_,g,.025)
    cyl(0,0,.18,.09,.36,ST,g,.01,24);return g
def boxc(x,y,z,c,g):    # 貨物コンテナ
    box(0+x,y,z,1.2,2.9,1.25,c,g,.03)
    for k in range(11):box(x,y-1.3+k*.26,z,1.24,.07,1.05,c,g,.015)
    for a in(-1,1):
        for b_ in(-1,1):box(x+a*.58,y+b_*1.42,z,.1,.1,1.28,D,g,.01)
N=120
if name in('cabin1','cabinb'):
    N=132;cabin(warm=.35);b=name=='cabinb'
    for x in((-1.5,-.45,1.35) if not b else (-1.9,.62)):seat(x,.95)
    q,tor,L=person(pose='sit');q.location=(-.45,1.0,.56) if not b else (.62,1.0,.56)
    for a in(-1,1):
        ua,fa,th,sh=L[a];th.rotation_euler=(1.45,0,0);sh.rotation_euler=(-1.4,0,0);ua.rotation_euler=(.35,a*-.12,0);fa.rotation_euler=(1.0,0,0)
    key(tor,'rotation_euler',[(1,(-.05,0,0)),(50,(-.05,0,.03)),(N,(-.20,0,.10 if not b else -.12))])
    area((0,4.6,2.6),(0,0,.7),260 if not b else 170,3.4,(.80,.90,1));area((0,-2.5,2.7),(0,2,1),16,2,(1,.86,.7));world((.05,.055,.065))
    if not b:cam((.55,-2.35,1.62),(.10,3,1.28),29,(.35,-1.35,1.58),(.0,3,1.28),N)
    else:cam((-.95,-.95,1.42),(.10,3,1.34),27,(-.62,-.55,1.42),(.10,3,1.34),N)
    go(N,samples=24)
elif name=='cabin2':
    N=183;cabin(warm=.35);q,tor,L=person(pose='walk',c=(.62,.66,.70));import mathutils
    for f in range(1,N+1,2):                    # 三分の一の重さ: 滞空の長い、ゆっくりした歩み
        ph=(f/61)*2*pi;u=f/N;hop=abs(math.sin(ph/2))**.9
        q.location=(-2.1+3.7*u,1.55,.80+.05+.17*hop);q.rotation_euler=(-.07,0,-pi/2+.10);q.keyframe_insert('location',frame=f);q.keyframe_insert('rotation_euler',frame=f)
        for a in(-1,1):
            s_=math.sin(ph/2)*0+math.cos(ph/2)*a;ua,fa,th,sh=L[a]
            for o,v in((th,(.50*s_+.08,0,0)),(sh,(-.30-.55*max(0,-s_)*1-.25*hop,0,0)),(ua,(-.50*s_,a*-.22,0)),(fa,(.55,0,0))):o.rotation_euler=v;o.keyframe_insert('rotation_euler',frame=f)
    seat(2.45,1.1);area((0,4.6,2.6),(0,0,.7),190,3.4,(.72,.86,1));area((0,-2.5,2.7),(0,2,1),26,2,(1,.86,.7));world((.05,.055,.065));cam((.2,-2.5,1.45),(.05,3,1.30),29,(.35,-2.2,1.45),(.15,3,1.30),N);go(N)
elif name=='cabin3':
    N=168;cabin(warm=.55);q,tor,L=person(pose='flt',c=(.20,.30,.36))
    key(q,'location',[(1,Vector((-1.15,1.75,1.15))),(N,Vector((-.82,1.95,1.33)))]);key(q,'rotation_euler',[(1,(-.75,.30,-.45)),(N,(-.95,.16,-.35))])
    for a in(-1,1):
        ua,fa,th,sh=L[a];th.rotation_euler=(.55+.12*a,a*-.10,0);sh.rotation_euler=(-.85+.15*a,0,0);ua.rotation_euler=((1.55 if a>0 else .7),a*-.40,0);fa.rotation_euler=(.35 if a>0 else .8,0,0)
        key(ua,'rotation_euler',[(1,ua.rotation_euler[:]),(N,(ua.rotation_euler[0]+.14,ua.rotation_euler[1]-.1*a,0))])
    e=emp(loc=(1.35,1.3,1.5));cyl(0,0,0,.045,.13,mat('cup',(.85,.86,.88),.3,0,0),e,.01,32);key(e,'location',[(1,Vector((1.45,1.3,1.62))),(N,Vector((1.15,1.35,1.78)))]);key(e,'rotation_euler',[(1,(0,0,0)),(N,(1.3,1.0,.4))],True)
    e=emp();box(0,0,0,.15,.02,.21,mat('book',(.55,.16,.10),.6,0,.1),e,.004);key(e,'location',[(1,Vector((2.0,1.7,1.0))),(N,Vector((1.85,1.6,1.16)))]);key(e,'rotation_euler',[(1,(.4,.2,0)),(N,(1.0,-.5,.7))],True)
    seat(-2.3,.9);seat(2.45,.9);area((0,4.6,2.2),(0,0,1),80,3.0,(.66,.82,1));area((1.5,-1.5,2.7),(-.5,2,1.2),40,1.5,(1,.80,.58));world((.035,.04,.05));cam((.30,-2.3,1.42),(.05,3,1.34),29,(.15,-1.9,1.42),(.05,3,1.34),N);go(N)
elif name in('yarn','snap'):
    N=168 if name=='yarn' else 150;SN=name=='snap';F1=mat('fib',(.045,.047,.052),.30,.55,.2);F2=mat('fib2',(.09,.095,.105),.34,.5,.2);H_=[emp('hl'),emp('hr')]
    cus=[]
    for h_ in(0,1):
        for m in(F1,F2):cu=bpy.data.curves.new('y','CURVE');cu.dimensions='3D';cu.bevel_depth=.022;cu.bevel_resolution=2;o=bpy.data.objects.new('y',cu);S.collection.objects.link(o);cu.materials.append(m);o.parent=H_[h_];cus.append(cu)
    for ply in range(3):
        for k in range(26):
            rr=.21*math.sqrt(random.random());a0=random.uniform(0,2*pi);xb=random.gauss(0,.30);ph=random.uniform(0,6);jt=random.uniform(.004,.012)
            def pt(x):
                T_=x*1.25+ply*2*pi/3;cx,cz=.235*math.cos(T_),.235*math.sin(T_);b_=a0-x*1.9;n=jt*math.sin(x*9+ph);return(x,cx+(rr+n)*math.cos(b_),cz+(rr+n)*math.sin(b_))
            for h_,(u,v) in enumerate(((-8,xb),(xb,8))):
                sp=cus[h_*2+k%2].splines.new('POLY');n=130;sp.points.add(n-1)
                for i in range(n):sp.points[i].co=(*pt(u+(v-u)*i/(n-1)),1)
    if not SN or 1:                              # 毛羽
        cu=bpy.data.curves.new('f','CURVE');cu.dimensions='3D';cu.bevel_depth=.006;cu.bevel_resolution=1;o=bpy.data.objects.new('f',cu);S.collection.objects.link(o);cu.materials.append(F2)
        for k in range(46):
            x=random.uniform(-6,6);t_=random.uniform(0,6.28);l=random.uniform(.3,.9);sp=cu.splines.new('POLY');sp.points.add(11);dx=random.uniform(-.8,.8)
            if SN and abs(x)<1.6:x+=3*(1 if x>0 else -1)
            for i in range(12):u=i/11;q=.40+l*.42*u*(1.4-u*.7);sp.points[i].co=(x+dx*u,q*math.cos(t_+u*.5),q*math.sin(t_+u*.5),1)
    if SN:
        key(H_[0],'location',[(1,Vector((0,0,0))),(66,Vector((-.03,0,0)))]);key(H_[1],'location',[(1,Vector((0,0,0))),(66,Vector((.03,0,0)))])
        for f,d in((68,.35),(70,.75),(74,1.15),(84,1.45),(N,1.62)):
            for h_,sg in((0,-1),(1,1)):H_[h_].location=(sg*d,0,-.02*d);H_[h_].keyframe_insert('location',frame=f)
        for h_,sg in((0,-1),(1,1)):key(H_[h_],'rotation_euler',[(66,(0,0,0)),(72,(sg*.5,0,0)),(N,(sg*.8,0,0))])
    area((-3,-4,5),(0,0,0),620,2.5);area((4,-2,-2.5),(0,0,0),300,1.6,(.42,.72,1));area((1,4,4),(0,0,0),900,2,(1,.76,.48));world((.022,.027,.036))
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,14,0),rotation=(pi/2,0,0));link(bpy.context.object,None,mat('bk',(.045,.062,.082),.9,0,.5,0,.15))
    if SN:cam((-.5,-6.6,.8),(0,0,0),44,(.35,-6.0,.5),(0,0,0),N,6.2,1.2)
    else:cam((-3.2,-4.0,1.0),(-2.0,0,0),44,(2.0,-4.4,.5),(2.4,0,0),N,4.3,1.3)
    go(N,alpha=False,samples=14)
elif name=='pillar':
    N=300;WD=mat('pen',(.86,.50,.10),.45,0,.05);TIP=mat('wd',(.72,.50,.30),.7,0,.2);LD=mat('ld',(.03,.03,.03),.4)
    fl=mat('fl2',(.13,.15,.175),.30,.1,.25,0,.8);box(0,0,-.05,60,60,.1,fl,None,0);box(0,9,0,60,.2,40,mat('bk2',(.075,.095,.12),.9,0,.3,0,.1),None,0)
    e=emp(loc=(-.80,-.62,0));cyl(0,0,.075,.004,.15,WD,e,.0004,6);cyl(0,0,.159,.004,.018,TIP,e,0,24,(0,0,0),.0012);cyl(0,0,.1695,.0012,.004,LD,e,0,16,(0,0,0),.0002)
    g=emp();cyl(0,0,6,.508,12,CB,g,0,128)
    for k in range(150):                          # 撚りの筋
        t_=2*pi*k/150;pr=cyl(.508*math.cos(t_),.508*math.sin(t_),6,.0105,12,CB,g,0,8)
    for f,v in((1,1),(172,1),(236,.0885),(N,.0885)):g.scale=(v,v,1);g.keyframe_insert('scale',frame=f)
    q,tor,L=person(pose='std',c=(.30,.34,.38));q.location=(1.55,.35,.83);q.rotation_euler=(0,0,.75)
    for a in(-1,1):L[a][0].rotation_euler=(.05*a,a*-.06,0);L[a][1].rotation_euler=(.15,0,0)
    area((-4,-4,5),(-.3,0,.8),420,2.5);area((4,-3,4),(.5,0,1),240,2,(1,.86,.68));area((0,5,5),(0,0,1),420,3,(.55,.78,1));world((.05,.06,.075))
    c_=cam((-.80,-1.12,.16),(-.80,-.62,.10),45);c_.animation_data_clear();fo=c_.data;fo.dof.use_dof=True;fo.dof.aperture_fstop=5.6
    for f,p_,t_ in((1,(-.83,-1.14,.17),(-.795,-.62,.105)),(38,(-.86,-1.20,.18),(-.79,-.62,.115)),(104,(-.35,-5.3,1.05),(.05,0,1.02)),(170,(-.30,-5.1,1.05),(.08,0,1.02)),(240,(-.42,-3.0,.72),(-.12,0,.62)),(N,(-.40,-2.85,.70),(-.12,0,.60))):
        c_.location=p_;c_.rotation_euler=(Vector(t_)-Vector(p_)).to_track_quat('-Z','Y').to_euler();c_.keyframe_insert('location',frame=f);c_.keyframe_insert('rotation_euler',frame=f);fo.dof.focus_distance=max(.4,(Vector(p_)-Vector((-.8,-.62,.1))).length);fo.dof.keyframe_insert('focus_distance',frame=f)
    go(N,alpha=False,samples=14)
elif name=='cargo':
    N=240;dk=mat('deck',(.40,.41,.41),.8,0,.35,0,.5);OR=mat('or',(.85,.36,.05),.5,.1,.25);YL=mat('yl',(.80,.62,.12),.6,0,.2)
    cyl(0,14,-.5,44,1,dk,None,.05,128)
    for x in range(-24,25,4):box(x,6,.01,.12,40,.02,mat('ln',(.55,.55,.53),.8),None,0)
    for x in(-9.4,9.4):box(x,0,.015,.25,24,.02,YL,None,0)
    for k in range(5):
        x=-7.2+k*3.6;m=OR if k==0 else mat(f'cg{k}',(.85,.36,.05),.5,.1,.25)
        for i in range(2):
            for j in range(3):boxc(x-.65+i*1.3,3+.0*j,.66+j*1.30,m,None)
        if k:
            nt=m.node_tree;b=nt.nodes['Principled BSDF'];al=b.inputs['Alpha']
            for f,v in((1,1.),(126+k*5,1.),(142+k*5,.10),(N,.10)):al.default_value=v;al.keyframe_insert('default_value',frame=f)
            m.surface_render_method='DITHERED'
    cyl(3,30,1.5,5,3,P,None,.2,64,(0,0,0),3.5);cyl(3,30,3.6,2.2,1.6,D,None,.1,48);box(3,30,60,.35,.05,120,mat('rb2',(.20,.22,.24),.4,.3),None,0)
    r=climber();r.scale=(1.0,)*3;r.location=(3,29.6,14);key(r,'location',[(1,Vector((3,29.6,10))),(N,Vector((3,29.6,21)))],True)
    for o in r.children:
        if o.dimensions.z>50:o.hide_render=True
    sun(4.2,60,-55,(1,.90,.76),.02);world((.30,.38,.48));cam((-8.5,-13.5,3.3),(-3.0,6,1.35),35,(-2.2,-15.5,3.5),(.2,6,1.35),N);go(N)
elif name=='down':
    N=150;r=climber();r.location=(0,0,0);key(r,'rotation_euler',[(1,(0,0,.3)),(N,(0,0,.75))],True)
    sun(5,50,-38);sun(1.0,150,40,(.5,.7,1),.3);world((.03,.036,.046));c_=cam((4.6,-6.4,17.5),(.9,-1.2,0),35,(4.0,-5.6,14.5),(.8,-1.1,0),N)
    from bpy_extras.object_utils import world_to_camera_view as wv
    for f in(1,N):S.frame_set(f);S.render.resolution_x=1920;S.render.resolution_y=1080;v=wv(S,c_,Vector((0,0,-1e6)));print('VP',f,v.x*1920,(1-v.y)*1080)
    go(N)
elif name in('climb','climbhot'):
    r=climber(name=='climbhot');sun(5,62,-38);sun(1.3,150,40,(.5,.7,1),.3);world((.02,.024,.032))
    r.rotation_euler=(0,0,.35);r.keyframe_insert('rotation_euler',frame=1);r.rotation_euler=(0,0,.95);r.keyframe_insert('rotation_euler',frame=144);lin(r)
    cam((0,-21,-3.9),(0,0,0),58);go(144,1100,1080)
elif name=='globe':
    earthball()
    sun(4.6,72,-48);world((.0015,.002,.003));cam((0,-9,0),(0,0,0),120);go(1,2200,2200,samples=64)
elif name=='ship':
    r=emp();N=132
    cyl(0,0,0,.95,3.0,P,r,.05,32,(0,pi/2,0));cyl(0,0,0,1.0,.3,D,r,.02,32,(0,pi/2,0))
    for x in(-1.1,1.1):cyl(x,0,0,1.0,.12,M,r,.02,32,(0,pi/2,0))
    def grp(d,f0,f1):
        g=emp(p=r);key(g,'location',[(1,Vector(d)),(f0,Vector(d)*.8),(f1,Vector((0,0,0)))]);return g
    g=grp((-7,1.0,.6),8,58)          # 糸のドラム
    cyl(-2.6,0,0,1.5,1.5,CB,g,.0,64,(0,pi/2,0))
    for x in(-3.45,-1.75):cyl(x,0,0,1.75,.14,R,g,.03,64,(0,pi/2,0))
    g=grp((8,-.6,-1.2),20,74)        # 推進部
    cyl(2.5,0,0,.8,1.6,P,g,.04,32,(0,pi/2,0))
    for k in range(4):
        t=pi/4+k*pi/2;cyl(3.6,.5*math.cos(t),.5*math.sin(t),.2,.6,D,g,.01,24,(0,pi/2,0),.34)
    for s in(1,-1):                   # 太陽電池
        g=grp((0,0,s*7),36,92)
        rod((0,0,s*.9),(0,0,s*6.4),.06,D,g)
        for j in range(5):box(0,0,s*(1.95+j*1.02),2.6,.05,.96,SO,g,.01);box(0,-.035,s*(1.95+j*1.02),2.6,.01,.02,ST,g,0)
        for x in(-1.31,1.31):box(x,0,s*4,.04,.07,5.2,ST,g,0)
    for i in range(40):
        t=random.uniform(0,2*pi);box(random.uniform(-1.4,1.4),1.0*math.cos(t),1.0*math.sin(t),random.uniform(.1,.35),.12,random.uniform(.06,.2),random.choice((P,D,G,M)),r,.01,(t,0,0))
    r.rotation_euler=(.25,-.12,.35);r.keyframe_insert('rotation_euler',frame=1);r.rotation_euler=(.32,-.06,.75);r.keyframe_insert('rotation_euler',frame=N);lin(r)
    sun(5.5,58,-30);sun(1.4,140,60,(.5,.7,1),.3);world((.02,.024,.032));cam((0,-24,2.4),(0,0,0),42,(0,-21,1.6),N=N);go(N)
elif name=='unfold':
    N=192;r=emp();a=1.45;h=3.6
    def unit(c,rot,f0,f1,off,sh):
        # 正三角形(辺a)→正六角形(辺a): 面積ちょうど6倍
        tri=[];hx=[];Rt=a/math.sqrt(3)
        for k in range(6):
            t=k*pi/3
            rr=Rt if k%2==0 else Rt/2
            tri.append((rr*math.cos(t),rr*math.sin(t)));hx.append((a*math.cos(t),a*math.sin(t)))
        def ring(pts,s=1):return[(x*s,y*s) for x,y in pts]
        obs=[]
        me=bpy.data.meshes.new('u');V=[(x,y,z) for z in(-h/2,h/2) for x,y in tri];F=[(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)]+[tuple(range(5,-1,-1)),tuple(range(6,12))];me.from_pydata(V,[],F)
        o=bpy.data.objects.new('u',me);S.collection.objects.link(o);me.materials.append(M);me.materials.append(P)
        for k,f in enumerate(me.polygons):f.material_index=1 if k>5 or k%2==0 else 0
        o.shape_key_add(name='b');s=o.shape_key_add(name='h')
        for k,(x,y) in enumerate(hx*2):s.data[k].co=(x,y,-h/2 if k<6 else h/2)
        s.value=0;s.keyframe_insert('value',frame=f0);s.value=1;s.keyframe_insert('value',frame=f1)
        b=o.modifiers.new('b','BEVEL');b.width=.05;b.segments=3
        o.parent=r;o.rotation_euler=(0,0,rot)
        # 縁の枠
        w=o.copy();w.data=o.data;S.collection.objects.link(w);wf=w.modifiers.new('w','WIREFRAME');wf.thickness=.11;wf.use_replace=True
        w.modifiers.remove(w.modifiers['b']);w.parent=r;w.material_slots[0].link='OBJECT';w.material_slots[0].material=D;w.material_slots[1].link='OBJECT';w.material_slots[1].material=D
        for q in(o,w):key(q,'location',[(1,Vector((*c,0))),(sh,Vector((*c,0))),(f0,Vector((*off,0)))])
    d=a/math.sqrt(3)*1.02
    for k in range(3):
        t=k*2*pi/3+pi/2
        # 隣り合う三角形: 中心に頂点を向けて束ねる
        c=(d*math.cos(t),d*math.sin(t));D2=a*1.0+.12;off=(D2*math.cos(t),D2*math.sin(t))
        unit(c,t+pi,70,150,off,40) if 0 else unit(c,t+pi,72,150,off,44)
    r.rotation_euler=(.95,0,.2);r.keyframe_insert('rotation_euler',frame=1);r.rotation_euler=(.8,0,.75);r.keyframe_insert('rotation_euler',frame=N);lin(r)
    sun(4.6,45,-45);sun(.6,150,60,(.5,.7,1),.3);world((.03,.035,.045));cam((0,-15,0),(0,0,0),50);go(N,1300,1080)
elif name in('debris','debris2'):
    N=120;close=name=='debris2'
    for i in range(16 if close else 34):
        e=emp();k=random.randrange(4);s=random.uniform(.13,.36)*(1.25 if close else .85)
        if k==0:box(0,0,0,s*3,s*2,s*.08,SO,e,.005);box(0,0,s*.06,s*3,s*.05,s*.05,ST,e,0)
        elif k==1:cyl(0,0,0,s*.5,s*1.6,P,e,.01,20)
        elif k==2:box(0,0,0,s*1.3,s*.8,s*.3,G,e,.02);box(s*.4,s*.3,s*.2,s*.4,s*.4,s*.3,D,e,.01)
        else:box(0,0,0,s*2.2,s*.25,s*.12,ST,e,.01);box(s*.9,s*.3,0,s*.2,s*.8,s*.1,ST,e,.01)
        y=random.uniform(-6,14);z=random.uniform(-4.5,4.5)*(1+y/14);sp=random.uniform(9,16)*(1.3 if close else .9)
        x0=random.uniform(-16,8);key(e,'location',[(1,Vector((x0-sp*.5,y,z))),(N,Vector((x0+sp,y,z-sp*.12)))],True)
        a=[random.uniform(-7,7) for _ in range(3)];key(e,'rotation_euler',[(1,(0,0,0)),(N,a)],True)
    sun(6,60,-60);sun(.5,160,30,(.5,.7,1),.3);world((.02,.024,.03));cam((0,-15,0),(0,0,0),35);go(N,blur=True,samples=32)
elif name in('cubes','cubes2'):
    N=150;r=emp()
    def sat(p):
        g=emp(p=p)
        box(0,0,0,1,1,1,SO,g,.02)
        for sx in(-1,1):
            for sy in(-1,1):box(sx*.49,sy*.49,0,.07,.07,1.06,ST,g,.01)
        for sz in(-1,1):box(0,0,sz*.5,1.02,1.02,.06,ST,g,.01)
        for f in((0,-1),(0,1)):box(-.22,f[1]*.51,.0,.4,.01,.8,D,g,0);box(.22,f[1]*.51,0,.4,.01,.8,D,g,0)
        cyl(0,0,.55,.14,.08,G,g,.01,24);rod((.45,.45,.5),(.9,.9,1.3),.012,ST,g);rod((-.45,-.45,-.5),(-1.0,-.8,-1.2),.012,ST,g);return g
    if name=='cubes':
        q=emp()                     # ISSの一部(簡略)
        for x in(-5,-2.2,.6):cyl(x,0,0,1.25,2.6,P,q,.08,40,(0,pi/2,0));cyl(x+1.4,0,0,1.0,.3,D,q,.02,40,(0,pi/2,0))
        for i in range(16):
            for (y,z) in((1.9,2.0),(1.9,2.7),(2.6,2.0),(2.6,2.7)):rod((-12+i*1.5,y,z),(-10.5+i*1.5,y,z),.05,ST,q)
            rod((-12+i*1.5,1.9,2),(-10.5+i*1.5,2.6,2.7),.035,ST,q);rod((-12+i*1.5,2.6,2),(-10.5+i*1.5,1.9,2.7),.035,ST,q);rod((-12+i*1.5,1.9,2.7),(-10.5+i*1.5,1.9,2),.035,ST,q)
        for x in(-9.5,-6.5):
            for j in range(12):box(x,2.2,3.4+j*.72,2.3,.04,.68,SO,q,.0)
        for i in range(70):
            t=random.uniform(0,2*pi);box(random.uniform(-6,1.8),1.28*math.cos(t),1.28*math.sin(t),random.uniform(.1,.5),.12,random.uniform(.06,.3),random.choice((P,D,G,M)),q,.01,(t,0,0))
        q.location=(-4.2,6,3.2);q.rotation_euler=(-.25,.1,.25)
        for i,(a,b) in enumerate((((-1.5,3,1.2),(2.6,-7,-1.0)),((-1.2,3,.7),(3.9,-6.4,-1.9)))):
            g=sat(None);g.scale=(.62,)*3;key(g,'location',[(1,Vector(a)),(N,Vector(b))],True);key(g,'rotation_euler',[(1,(0,.2,i)),(N,(.5,.7,i+.9))],True)
        cam((0,-14,0),(0,0,0),38)
    else:
        a=sat(None);b=sat(None);key(a,'location',[(1,Vector((-.8,0,-.35))),(110,Vector((-4.2,0,-1.7))),(N,Vector((-4.3,0,-1.75)))]);key(b,'location',[(1,Vector((.8,0,.35))),(110,Vector((4.2,0,1.7))),(N,Vector((4.3,0,1.75)))])
        for g in(a,b):g.scale=(1.1,)*3;g.rotation_euler=(.4,1.18,.3)
        t=box(0,0,0,1,.02,.2,mat('tape',(.9,.72,.4),.4,.3,.2),None,0);t.rotation_euler=(0,-.385,0)
        key(t,'scale',[(1,Vector((.3,1,1))),(110,Vector((7.6,1,1))),(N,Vector((7.8,1,1)))])
        cam((0,-15,1),(0,0,0),42)
    sun(6,58,-30);sun(1.6,140,50,(.5,.7,1),.3);world((.025,.03,.04));go(N)
elif name=='spool':
    N=168;W=mat('ped',(.72,.73,.75),.35,.6,.15);f=mat('floor',(.10,.115,.13),.28,.2,.3)
    # 黒い撚糸を巻いた小さなボビン
    cyl(0,0,1.0,.62,2.0,W,None,.03,96,(0,pi/2,0)) if 0 else None
    g=emp(loc=(0,0,1.25))
    for x in(-1.15,1.15):cyl(x,0,0,1.2,.1,W,g,.03,96,(0,pi/2,0));cyl(x*1.05,0,0,.35,.1,D,g,.02,48,(0,pi/2,0))
    cu=bpy.data.curves.new('y','CURVE');cu.dimensions='3D';cu.bevel_depth=.019;cu.bevel_resolution=2
    for lay in range(2):
        sp=cu.splines.new('POLY');n=54*36;sp.points.add(n-1)
        for i in range(n):
            t=2*pi*i/36;x=-1.06+2.12*i/n;rr=.92+lay*.033+.006*math.sin(t*.37+lay);sp.points[i].co=((x if lay==0 else -x)+.004*math.sin(i*1.7),rr*math.cos(t),rr*math.sin(t),1)
    sp=cu.splines.new('POLY');sp.points.add(1);sp.points[0].co=(.35,-.955,0,1);sp.points[1].co=(1.1,-9,-1.16,1)
    y=bpy.data.objects.new('y',cu);S.collection.objects.link(y);cu.materials.append(CB);y.parent=g
    cyl(0,0,1.25,.9,2.1,CB,None,0,64,(0,pi/2,0));box(0,0,.02,40,40,.04,f,None,0)
    cyl(3.6,3.4,.9,.6,1.8,W,None,.04,64);box(-4,4,1.2,2.4,1.2,2.4,D,None,.06);box(5.5,6,2,3,1,4,mat('b2',(.2,.25,.3),.5),None,.05)
    area((-4,-3,6),(0,0,1),520,3);area((5,2,4),(0,0,1),260,1.2,(1,.86,.68));area((0,5,5),(0,0,1.4),300,2,(.6,.8,1));world((.035,.042,.05))
    cam((-3.0,-5.4,3.0),(.05,0,1.15),62,(-1.2,-5.2,2.3),(.15,0,1.2),N,5.2,1.1);go(N,alpha=False,samples=32)
elif name=='tester':
    N=168;W=mat('ped',(.60,.62,.65),.3,.9,.15)
    for s in(1,-1):
        g=emp(loc=(0,0,s*1.55));cyl(0,0,s*1.4,.42,1.6,W,g,.04,64);box(0,0,.32*s,1.3,.75,.9,W,g,.06)
        for q in(1,-1):box(q*.36,0,-.42*s,.5,.6,.75,D,g,.05);cyl(q*.95,0,-.42*s,.13,.7,ST,g,.02,32,(0,pi/2,0));cyl(q*1.35,0,-.42*s,.26,.16,D,g,.03,32,(0,pi/2,0))
        key(g,'location',[(1,Vector((0,0,s*1.52))),(N,Vector((0,0,s*(1.60 if s>0 else 1.52))))],True)
    # 二本撚り
    cu=bpy.data.curves.new('y','CURVE');cu.dimensions='3D';cu.bevel_depth=.013;cu.bevel_resolution=2
    for j in range(3):
        sp=cu.splines.new('POLY');n=500;sp.points.add(n-1)
        for i in range(n):t=i*.32+j*2*pi/3;sp.points[i].co=(.014*math.cos(t),.014*math.sin(t),-1.3+2.6*i/n,1)
    y=bpy.data.objects.new('y',cu);S.collection.objects.link(y);cu.materials.append(CB)
    for x in(-2.6,2.6):cyl(x,1.4,0,.22,14,W,None,.01,48)
    box(0,6,0,30,.2,20,mat('wall',(.24,.29,.33),.7,0,.2,0,.4),None,0);box(-4,4.5,-1,2,1,3,mat('b3',(.5,.55,.6),.5),None,.1);box(4.4,4.8,.8,1.6,.6,1.1,mat('scr',(.15,.5,.6),.5,0,.3,1.2),None,.05)
    area((-4,-4,3),(0,0,0),330,2.5);area((4,1,2),(0,0,0),330,1,(1,.86,.7));area((-3,4,-2),(0,6,0),160,3,(.6,.8,1));world((.03,.036,.044))
    cam((-1.6,-7.6,.7),(0,0,0),52,(-.6,-5.0,.25),(0,0,0),N,5.9,1.0);go(N,alpha=False,samples=32)
elif name=='holder':
    N=150;r=emp()
    box(0,0,0,5.2,.5,3.4,ST,r,.06);box(0,-.27,0,4.8,.06,3.0,D,r,.02);box(0,.27,0,4.8,.06,3.0,D,r,.02)
    for f in(-1,1):
        for i in range(9):
            x=-2.0+i*.5
            cyl(x,f*.36,0,.035 if i%3 else .06,2.3,CB if i%2 else mat(f'y{i}{f}',(.22,.21,.20),.5,.4),r,0,16)
            for z in(-1.2,1.2):box(x,f*.36,z,.3,.14,.2,ST if i%2 else G,r,.02)
        for z in(-1.45,1.45):box(0,f*.32,z,4.9,.1,.12,P,r,.02)
    for x in(-2.5,2.5):
        for z in(-1.6,1.6):cyl(x,-.3,z,.09,.12,G,r,.01,20,(pi/2,0,0))
    box(0,0,-2.3,1.0,.8,1.4,P,r,.06);box(0,0,-3.4,2.2,1.6,1.0,M,r,.08);rod((0,0,-3.8),(0,0,-9),.5,P,r,40)
    r.rotation_euler=(.12,.05,-.65);r.keyframe_insert('rotation_euler',frame=1);r.rotation_euler=(.12,.05,2.55);r.keyframe_insert('rotation_euler',frame=N);lin(r)
    sun(5,60,-28);sun(1.7,140,50,(.5,.7,1),.3);world((.03,.036,.046));cam((0,-15,1.0),(0,0,-.5),48);go(N)
elif name=='cnt':
    N=192;r=emp();A=mat('atom',(.10,.12,.15),.25,.6,0);B2=mat('bond',(.33,.40,.46),.35,.5,0)
    n=9;cc=.42;Rr=math.sqrt(3)*cc*n/(2*pi);pts=[];L=34
    for i in range(L):   # アームチェア風の筒を格子から直接生成
        z=i*cc*.75*1.0
        for k in range(n):
            t=2*pi*(k+(.5 if (i//1)%2 else 0))/n;pts.append((i,k,t,z))
    zs=[]
    for i in range(L):zs.append((i//2)*1.5*cc+(i%2)*.5*cc)
    P3={}
    for i in range(L):
        for k in range(n):
            sh=((i+1)//2)%2*.5;t=2*pi*(k+sh)/n;P3[i,k]=(Rr*math.cos(t),Rr*math.sin(t),zs[i]-zs[-1]/2,sh)
    base=sph(0,0,0,.105,A);base.hide_render=False
    for v in P3.values():o=base.copy();o.location=v[:3];o.parent=r;S.collection.objects.link(o)
    base.location=(0,0,900)
    V=list(P3.items())
    for i,(a,p) in enumerate(V):
        for b,q in V[i+1:i+1+3*n]:
            if (Vector(p[:3])-Vector(q[:3])).length<cc*1.12:rod(p[:3],q[:3],.034,B2,r,8)
    r.rotation_euler=(0,1.28,0);e=emp();r.parent=e;r.rotation_mode='XYZ'
    r.rotation_euler=(0,0,0);k0=emp(p=None);e.rotation_euler=(.12,1.25,.2)
    key(r,'rotation_euler',[(1,(0,0,0)),(N,(0,0,1.6))],True)
    area((-5,-5,6),(0,0,0),900,3);area((5,-2,-3),(0,0,0),420,2,(.45,.75,1));area((2,5,4),(0,0,0),700,2,(1,.75,.45));world((.02,.026,.034))
    cam((-2.0,-7.5,.4),(-.6,0,0),45,(1.2,-6.6,.3),(.5,0,0),N,6.4,1.4);go(N,samples=32)
elif name=='bundle':
    N=168;T=mat('tube',(.10,.115,.14),.3,.6,.1);C2=mat('tip',(.95,.55,.18),.4,.2,0,.6)
    # 短い筒の束。つなぎ目(端)を橙で示す
    for ring in range(4):
        m=1 if ring==0 else ring*6
        for k in range(m):
            t=2*pi*k/m;y,z=ring*.36*math.cos(t),ring*.36*math.sin(t);x=-9+random.uniform(0,2.5)
            while x<9:
                l=random.uniform(2.0,4.2);cyl(x+l/2,y,z,.165,l,T,None,.0,20,(0,pi/2,0));cyl(x+.035,y,z,.168,.07,C2,None,0,20,(0,pi/2,0));x+=l+.16
    area((-4,-5,5),(0,0,0),800,3);area((5,-3,-3),(0,0,0),320,2,(.45,.75,1));area((2,5,4),(0,0,0),700,2,(1,.8,.55));world((.02,.026,.034))
    cam((-4.2,-6.2,1.8),(-1.5,0,0),42,(3.0,-6.8,1.3),(1.2,0,0),N,6.6,1.6);go(N,samples=32)
elif name=='pov':                      # サムネイル: 透明な床に立って、足元の地球を見下ろす一人称。単位m
    FX,EX,ER,RO,CXB,PIT,LN=0,.16,25,0,1.75,44,20
    PN=mat('pn',(.16,.17,.19),.5,.3,.2,0,5);TR=mat('tr',(.03,.035,.045),.4,.4,.1);LE=mat('le',(1,.62,.25),.5,0,0,7);JN=mat('jn',(.035,.075,.19),.95,0,.35,0,30);RD=mat('rd',(.75,.03,.03),.6,0,.1,0,20);WT=mat('wt',(.88,.88,.86),.6,0,.05)
    def ring(w,h,t,z0,m,cx,cy,rd):          # 角の丸い枠
        bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,z0));o=bpy.context.object;o.scale=(w,h,t);bpy.ops.object.transform_apply(location=False,rotation=False);return link(o,None,m)
    def hole(o,w,h,cx,cy,rd):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,0));c=bpy.context.object;c.scale=(w,h,6);bpy.ops.object.transform_apply(location=False,rotation=False)
        bm=c.data;import bmesh;q=bmesh.new();q.from_mesh(bm);ed=[e_ for e_ in q.edges if abs(e_.verts[0].co.z-e_.verts[1].co.z)>1];bmesh.ops.bevel(q,geom=ed,offset=rd,segments=14,affect='EDGES',profile=.5);q.to_mesh(bm);q.free()
        m_=o.modifiers.new('c','BOOLEAN');m_.operation='DIFFERENCE';m_.object=c;m_.solver='EXACT';c.hide_render=True
    CX,CY,WW,HH=-.35,1.75,5.0,3.5
    for w,h,t,z0,m,ex in((14,12,.16,-.10,PN,.30),(WW+.42,HH+.42,.10,-.02,TR,.06),(WW+.08,HH+.08,.03,-.06,LE,0)):
        o=ring(w,h,t,z0,m,CX,CY,0);hole(o,WW+ex,HH+ex,CX,CY,.55)
    for sx_,rz in((-1,.10),(1,-.13)):       # 靴と脚
        e=emp('ft',None,(FX+sx_*.23,.86,.0));e.rotation_euler=(0,0,rz);e.scale=(1.95,)*3
        def el(x,y,z,a_,b_,c_,m):
            o=sph(x,y,z,1,m,e);o.scale=(a_,b_,c_);return o
        el(0,.10,.022,.062,.105,.026,WT);el(0,-.09,.022,.050,.085,.026,WT);box(0,0,.022,.098,.20,.046,WT,e,.02)
        el(0,.10,.050,.055,.092,.046,RD);el(0,-.02,.065,.047,.12,.062,RD);el(0,-.10,.07,.044,.065,.07,RD);el(0,.155,.046,.047,.045,.034,WT)
        for k in range(5):rod((-.030,.085-k*.028,.090+k*.009),(.030,.085-k*.028+.008*(-1)**k,.090+k*.009),.0055,WT,e)
        a1,b1=Vector((0,-.085,.10)),Vector((-sx_*.02,-.52,.52));dv=b1-a1;bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.056,radius2=.070,depth=dv.length,location=(a1+b1)/2);o=bpy.context.object;o.rotation_euler=dv.to_track_quat('Z','Y').to_euler();link(o,e,JN,0,1)
        bpy.ops.mesh.primitive_torus_add(major_radius=.057,minor_radius=.010,location=(0,-.085,.105),rotation=(.9,0,0));o=bpy.context.object;link(o,e,JN,0,1)
    eye=Vector((0,-.05,1.62));d=Vector((EX,1.0,-1.02)).normalized();ce=eye+d*60
    G=emp('G',None,ce);G.rotation_mode='QUATERNION';G.rotation_quaternion=(-d).to_track_quat('Z','Y');q=emp('ax',G);q.rotation_euler=(-pi/2,0,RO);o=earthball();o.parent=q;o.scale=(ER,)*3
    a_=Vector((CXB,4.5,-.42));b_=ce-d*ER*.99;v=b_-a_;bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.10,depth=v.length*1.0,location=(a_+b_)/2);o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();link(o,None,mat('glow',(.55,.8,1),.5,0,0,9))
    l_=sun(4.5,50,-60,(1,.97,.92));l_.data.use_shadow=False
    area((-1.5,-.8,2.6),(FX,.6,0),70,1.2,(1,.90,.78));area((1.8,2.6,-1.6),(FX,.5,.1),40,1.6,(.45,.7,1));world((.05,.06,.08))
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;co.location=eye;co.rotation_euler=(math.radians(PIT),0,0);c.lens=LN;c.shift_x=-.17;c.clip_start=.05;c.clip_end=500
    S.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e_.identifier for e_ in S.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.film_transparent=True;S.eevee.taa_render_samples=48;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
    S.render.filepath=OUT+'../thumb/pov.png';bpy.ops.render.render(write_still=True)
elif name=='ascend':                   # 冒頭: 地球の上から先端の重りまで、糸の周りを回り込みながら昇る。長さは地球の半径=100
    T0,TE=4.0,15.0;N=int((TE-T0)*24)+1
    LT=mat('win',(1,.80,.52),.5,0,0,3.)
    q=emp('ax');q.rotation_euler=(-pi/2,0,0);o=earthball();o.parent=q;o.scale=(100,)*3
    cyl(0,0,285,.75,372,mat('cab',(.55,.58,.60),.4,.2,0,.06),None,0,12)
    r=climber();r.scale=(7.3,)*3;r.location=(0,0,180);r.rotation_euler=(0,0,.6)
    for x in list(r.children):
        if x.dimensions.z>50*1 and x.dimensions.x<1:bpy.data.objects.remove(x)
    sg=emp('st');station(sg);sg.scale=(15,)*3;sg.location=(0,0,302);sg.rotation_euler=(0,0,.5)
    e=emp('en');endring(e);e.scale=(78,)*3;e.location=(0,0,472)
    sun(5,70,-48,(1,.97,.92));
    for l_ in(sun(.9,176,40,(.45,.66,1),.5),sun(.6,82,60,(.62,.76,1),.5),sun(.4,75,-150,(.8,.88,1),.5)):l_.data.use_shadow=False   # 地球の照り返し
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;nn=nt.nodes.new;L=nt.links.new;bg=nt.nodes['Background'];tc=nn('ShaderNodeTexCoord');vo=nn('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=85;L(tc.outputs['Generated'],vo.inputs[0])
    cr=nn('ShaderNodeValToRGB');k=cr.color_ramp.elements;k[0].position=0;k[0].color=(1,1,1,1);k[1].position=.085;k[1].color=(0,0,0,1);L(vo.outputs['Distance'],cr.inputs[0])
    sx=nn('ShaderNodeSeparateColor');L(vo.outputs['Color'],sx.inputs[0]);pw=nn('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=3.5;L(sx.outputs[0],pw.inputs[0]);mu=nn('ShaderNodeMath');mu.operation='MULTIPLY';L(cr.outputs[0],mu.inputs[0]);L(pw.outputs[0],mu.inputs[1])
    mx=nn('ShaderNodeMixRGB');mx.inputs[1].default_value=(.0012,.0018,.0035,1);mx.inputs[2].default_value=(.75,.82,1,1);L(mu.outputs[0],mx.inputs[0]);L(mx.outputs[0],bg.inputs[0])
    # 時刻, 方位(度), 糸からの距離, 高さ, 見る高さ, 横ずれ, 傾き(度), レンズ
    K=[(4.0,335,24,112,330,0,-10,20),(5.3,305,50,138,205,4,-7,21),(6.3,275,64,184,180,8,3,24),(7.3,250,62,236,150,3,9,22),(8.4,232,95,268,322,-6,4,21),(9.5,214,128,312,300,8,-6,24),(10.5,198,104,392,290,2,-10,22),(11.4,184,134,428,480,-8,-4,21),(12.3,168,100,556,420,4,6,22),(13.2,160,260,520,360,-10,28,28),(14.3,163,900,232,214,-27,54,45),(15.0,164,1010,209,209,-28.1,57,50)]
    def sm(t,j):
        v=lambda i:math.log(K[i][j]) if j in(2,7) else K[i][j]
        i=max(k for k in range(len(K)-1) if K[k][0]<=t+1e-9);tg=lambda i:0 if i in(0,len(K)-1) and j not in(1,3) else (v(min(i+1,len(K)-1))-v(max(i-1,0)))/(K[min(i+1,len(K)-1)][0]-K[max(i-1,0)][0])
        h=K[i+1][0]-K[i][0];u=(t-K[i][0])/h;y=(2*u**3-3*u*u+1)*v(i)+(u**3-2*u*u+u)*h*tg(i)+(-2*u**3+3*u*u)*v(i+1)+(u**3-u*u)*h*(0 if i+1==len(K)-1 else tg(i+1));return math.exp(y) if j in(2,7) else y
    from mathutils import Matrix
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.clip_end=6000;c.clip_start=.5;co.rotation_mode='QUATERNION';pv=None
    for f in range(1,N+1):
        t=T0+(f-1)/24;a,ro,z,lz,off,rl,ln=[sm(t,j) for j in range(1,8)];a=math.radians(a);rt=Vector((-math.sin(a),math.cos(a),0));ps=Vector((ro*math.cos(a),ro*math.sin(a),z));fw=(rt*off+Vector((0,0,lz))-ps).normalized()
        rr=fw.cross(Vector((0,0,1))).normalized();up=rr.cross(fw);g=math.radians(rl);r2=rr*math.cos(g)-up*math.sin(g) if 0 else rr*math.cos(g)+up*math.sin(g);u2=up*math.cos(g)-rr*math.sin(g)
        q=Matrix((r2,u2,-fw)).transposed().to_quaternion()
        if pv and pv.dot(q)<0:q.negate()
        pv=q;co.location=ps;co.rotation_quaternion=q;c.lens=ln;co.keyframe_insert('location',frame=f);co.keyframe_insert('rotation_quaternion',frame=f);c.keyframe_insert('lens',frame=f)
    S.render.motion_blur_shutter=.45
    if mode=='thumb2':                 # サムネイルA改: 地球・光る糸・昇る機体だけ
        from bpy_extras.object_utils import world_to_camera_view as wv
        co.animation_data_clear();c.animation_data_clear();S.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e_.identifier for e_ in S.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
        S.render.resolution_x=1920;S.render.resolution_y=1080;S.eevee.taa_render_samples=64;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.image_settings.file_format='PNG'
        for g_ in(sg,e):
            for x in g_.children_recursive:x.hide_render=True
        cyl(0,0,500,1.5,802,mat('glow',(.55,.8,1),.5,0,0,9),None,0,16)
        for i,(a,ro,z,lz,off,rl,ln,rz) in enumerate([(238,215,232,152,-70,22,24,.6),(238,200,215,168,-75,18,24,.45),(238,240,262,150,-60,30,26,.6)]):
            r.rotation_euler=(0,0,rz);a=math.radians(a);rt=Vector((-math.sin(a),math.cos(a),0));ps=Vector((ro*math.cos(a),ro*math.sin(a),z));fw=(rt*off+Vector((0,0,lz))-ps).normalized();rr=fw.cross(Vector((0,0,1))).normalized();up=rr.cross(fw);g=math.radians(rl)
            co.location=ps;co.rotation_quaternion=Matrix((rr*math.cos(g)+up*math.sin(g),up*math.cos(g)-rr*math.sin(g),-fw)).transposed().to_quaternion();c.lens=ln;bpy.context.view_layer.update()
            print('PT',i,[(round(v.x*1920),round((1-v.y)*1080)) for v in(wv(S,co,Vector((0,0,h))) for h in(100,140,180,220,260))]);S.render.filepath=OUT+f'../thumb/b{i}.png';bpy.ops.render.render(write_still=True)
        sys.exit()
    if mode=='thumb':                  # サムネイル用の静止画(ぶれなし)。方位,距離,高さ,見る高さ,横ずれ,傾き,レンズ,地球の倍率
        co.animation_data_clear();c.animation_data_clear();S.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in S.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
        S.render.resolution_x=1920;S.render.resolution_y=1080;S.eevee.taa_render_samples=64;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.image_settings.file_format='PNG'
        for i,(a,ro,z,lz,off,rl,ln,sc) in enumerate([(172,100,585,390,-30,14,22,2.0),(160,150,560,360,-62,24,26,2.2),(185,120,120,330,-45,-16,20,1.0),(165,1010,209,209,-28.1,57,50,1.0)]):
            o.scale=(100*sc,)*3;o.location=(0,0,0);bpy.data.objects['ax'].location=(0,0,100-100*sc);a=math.radians(a);rt=Vector((-math.sin(a),math.cos(a),0));ps=Vector((ro*math.cos(a),ro*math.sin(a),z));fw=(rt*off+Vector((0,0,lz))-ps).normalized();rr=fw.cross(Vector((0,0,1))).normalized();up=rr.cross(fw);g=math.radians(rl)
            co.location=ps;co.rotation_quaternion=Matrix((rr*math.cos(g)+up*math.sin(g),up*math.cos(g)-rr*math.sin(g),-fw)).transposed().to_quaternion();c.lens=ln;S.render.filepath=OUT+f'../thumb/{i}.png';bpy.ops.render.render(write_still=True)
        sys.exit()
    if mode=='prev':
        S.render.resolution_percentage=25;mode='1-'+str(N);S.frame_step=20;OUT=OUT.rstrip('/')+'_prev/'
    go(N,alpha=False,samples=20,blur=mode!='prev')
