import sys,math,random,os,time
sys.path.insert(0,'/home/claude/bl/site')
import bpy,bmesh
from mathutils import Vector,Matrix,Euler
import numpy as np
V=Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=8; s.cycles.diffuse_bounces=4; s.cycles.glossy_bounces=4; s.cycles.transmission_bounces=8; s.cycles.transparent_max_bounces=12; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.cycles.sample_clamp_indirect=6; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='None'
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True
    return s
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c)+(1,)
def mat(name,col='#808080',rough=.5,metal=0,emit=None,es=0,trans=0,ior=1.45,alpha=1,spec=.5,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; i=b.inputs
    i['Base Color'].default_value=srgb(col); i['Roughness'].default_value=rough; i['Metallic'].default_value=metal; i['IOR'].default_value=ior; i['Transmission Weight'].default_value=trans; i['Alpha'].default_value=alpha; i['Specular IOR Level'].default_value=spec; i['Coat Weight'].default_value=coat
    if emit: i['Emission Color'].default_value=srgb(emit); i['Emission Strength'].default_value=es
    return m
def nodes(m): return m.node_tree.nodes,m.node_tree.links
def bump(m,scale=5,detail=6,strength=.2,dist=.05,kind='noise',rough_var=0,col_var=0,coord='Object'):
    n,l=nodes(m); b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; l.new(tc.outputs[coord],t.inputs['Vector'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist; l.new(t.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
    if rough_var:
        mr=n.new('ShaderNodeMapRange'); r=b.inputs['Roughness'].default_value; mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=max(.02,r-rough_var); mr.inputs['To Max'].default_value=r+rough_var; l.new(t.outputs['Fac'],mr.inputs['Value']); l.new(mr.outputs['Result'],b.inputs['Roughness'])
    if col_var:
        c=b.inputs['Base Color'].default_value[:]; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value=tuple(x*(1-col_var) for x in c[:3])+(1,); mx.inputs['B'].default_value=tuple(min(1,x*(1+col_var)) for x in c[:3])+(1,); l.new(t.outputs['Fac'],mx.inputs['Factor']); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    return m
def obj(name,me,m=None,loc=(0,0,0),rot=(0,0,0),smooth=False):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def mesh(name,v,f,m=None,**k):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],f); me.update(); return obj(name,me,m,**k)
def box(name,size,loc=(0,0,0),m=None,rot=(0,0,0),bev=0,seg=2):
    x,y,z=[a/2 for a in size]; o=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,loc=loc,rot=rot)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def cyl(name,r,h,loc=(0,0,0),m=None,rot=(0,0,0),n=48,r2=None,smooth=True,cap=True):
    r2=r if r2 is None else r2; v=[];f=[]
    for i in range(n):
        a=i/n*math.tau; v+=[(r*math.cos(a),r*math.sin(a),-h/2),(r2*math.cos(a),r2*math.sin(a),h/2)]
    for i in range(n): j=(i+1)%n; f.append((2*i,2*j,2*j+1,2*i+1))
    if cap: f+= [tuple(2*i for i in reversed(range(n))),tuple(2*i+1 for i in range(n))]
    o=mesh(name,v,f,m,loc=loc,rot=rot)
    if smooth:
        for i,p in enumerate(o.data.polygons): p.use_smooth=i<n
    return o
def lathe(name,prof,m=None,n=96,loc=(0,0,0),smooth=True,closed=False):
    v=[];f=[];k=len(prof)
    for i in range(n):
        a=i/n*math.tau
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for j in range(k-1 if not closed else k): a,b=i*k+j,((i+1)%n)*k+j; j2=(j+1)%k; f.append((a,b,((i+1)%n)*k+j2,i*k+j2))
    o=mesh(name,v,f,m,loc=loc,smooth=smooth); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle()>.6: e.smooth=False
    bm.to_mesh(o.data); bm.free(); return o
def tube(name,pts,r,m=None,n=12,closed=False,smooth=True):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=max(1,n//4); cu.use_fill_caps=True; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=closed; o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
    if m: cu.materials.append(m)
    return o
def beam(name,a,b,w,d,up,m=None,bev=.25,ext=0):
    """a-bを結ぶ角材。upは奥行き(d)の向き"""
    a,b=V(a),V(b); z=(b-a); L=z.length+ext*2; z.normalize(); y=V(up).normalized(); x=y.cross(z).normalized(); y=z.cross(x)
    o=box(name,(w,d,L),(0,0,0),m,bev=bev); M=Matrix((x,y,z)).transposed().to_4x4(); M.translation=(a+b)/2; o.matrix_world=M; return o
def light(kind,name,loc,energy,col='#FFFFFF',size=1,target=None,rot=None,size_y=None,spot=None,blend=.5):
    L=bpy.data.lights.new(name,kind); L.energy=energy; L.color=srgb(col)[:3]; o=bpy.data.objects.new(name,L); bpy.context.scene.collection.objects.link(o); o.location=loc
    if kind=='AREA': L.size=size; 
    if kind=='AREA' and size_y: L.shape='RECTANGLE'; L.size_y=size_y
    if kind in('POINT','SPOT'): L.shadow_soft_size=size
    if kind=='SUN': L.angle=size
    if spot: L.spot_size=math.radians(spot); L.spot_blend=blend
    if target is not None: o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    elif rot: o.rotation_euler=rot
    return o
def camera(loc,target,lens=35,fstop=None,focus=None,roll=0,shift=(0,0)):
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); bpy.context.scene.collection.objects.link(o); o.location=loc; q=(V(target)-V(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler(); c.lens=lens; c.sensor_width=36; c.clip_end=5000; c.shift_x,c.shift_y=shift
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (V(target)-V(loc)).length
    bpy.context.scene.camera=o; return o
def render(path,w=960,h=540,spp=48,exposure=0):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.cycles.samples=spp; s.view_settings.exposure=exposure; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.filepath=path+'.exr'
    t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,f'{w}x{h}@{spp}',round(time.time()-t,1),'s',flush=True)
def load(path):
    im=bpy.data.images.load(path+'.exr',check_existing=False); a=np.empty(im.size[0]*im.size[1]*im.channels,np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],im.channels)[::-1,:,:3].copy(); bpy.data.images.remove(im); return a
def person(loc,h=1.72,face=0,m=None,pose='stand',seed=0):
    """棒人形にSkinモディファイアで肉をつけた人"""
    P={'hip':(0,0,.53),'waist':(0,0,.62),'chest':(0,-.005,.74),'neck':(0,0,.835),'head':(0,.012,.90),'top':(0,.012,.955),
       'shL':(.095,0,.79),'elL':(.135,-.01,.64),'waL':(.145,.03,.50),'haL':(.143,.045,.455),'shR':(-.095,0,.79),'elR':(-.135,-.01,.64),'waR':(-.145,.03,.50),'haR':(-.143,.045,.455),
       'hiL':(.052,0,.50),'knL':(.060,.012,.275),'anL':(.062,-.01,.045),'toL':(.072,.075,.018),'hiR':(-.052,0,.50),'knR':(-.056,.002,.275),'anR':(-.060,-.02,.045),'toR':(-.072,.065,.018)}
    R={'hip':(.085,.062),'waist':(.076,.056),'chest':(.098,.066),'neck':(.034,.034),'head':(.050,.056),'top':(.036,.042),'shL':(.043,.043),'elL':(.030,.030),'waL':(.024,.026),'haL':(.020,.026),'shR':(.043,.043),'elR':(.030,.030),'waR':(.024,.026),'haR':(.020,.026),'hiL':(.060,.058),'knL':(.042,.044),'anL':(.030,.034),'toL':(.026,.018),'hiR':(.060,.058),'knR':(.042,.044),'anR':(.030,.034),'toR':(.026,.018)}
    if pose=='touch': P.update({'elR':(-.17,.10,.70),'waR':(-.16,.25,.78),'haR':(-.158,.30,.80)})
    if pose=='look': P.update({'head':(0,-.012,.898),'top':(0,-.034,.948)})
    ks=list(P); E=[('hip','waist'),('waist','chest'),('chest','neck'),('neck','head'),('head','top')]
    for s in 'LR': E+=[('chest','sh'+s),('sh'+s,'el'+s),('el'+s,'wa'+s),('wa'+s,'ha'+s),('hip','hi'+s),('hi'+s,'kn'+s),('kn'+s,'an'+s),('an'+s,'to'+s)]
    me=bpy.data.meshes.new('person'); me.from_pydata([V(P[k])*h for k in ks],[(ks.index(a),ks.index(b)) for a,b in E],[]); o=obj('person',me,m); o.modifiers.new('skin','SKIN'); sv=me.skin_vertices[0].data
    for i,k in enumerate(ks): sv[i].radius=(R[k][0]*h,R[k][1]*h)
    sv[0].use_root=True; sub=o.modifiers.new('sub','SUBSURF'); sub.levels=2; sub.render_levels=2; o.location=loc; o.rotation_euler=(0,0,face)
    for md in o.modifiers:
        if md.type=='SKIN': md.use_smooth_shade=True
    return o
# ---- レイヤー書き出し(明かりごと・奥行き・位置・向き) ----
def rlay(name,w=2304,h=1296,spp=64,lights=None,world=None,hide=(),holdout=(),aux=False,transparent=True):
    """lights: 点ける明かりの名前の頭(リスト) / None=全部。world: 世界の明るさ(None=そのまま)。hide/holdout: 物の名前の頭"""
    s=bpy.context.scene; vl=bpy.context.view_layer; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.film_transparent=transparent
    for p in('z','position','normal','diffuse_color'): setattr(vl,'use_pass_'+p,aux)
    st=[]; bg=[n for n in s.world.node_tree.nodes if n.type=='BACKGROUND'][0]; w0=bg.inputs['Strength'].default_value
    em=[]
    for o in s.objects:
        st.append((o,o.hide_render,o.is_holdout)); 
        if o.type=='LIGHT' and lights is not None: o.hide_render=o.hide_render or not any(o.name.startswith(k) for k in lights)
        if any(o.name.startswith(k) for k in hide): o.hide_render=True
        if any(o.name.startswith(k) for k in holdout): o.is_holdout=True
    if lights is not None:
        for m in bpy.data.materials:
            if m.use_nodes and m.name.startswith('emi_') and not any(m.name[4:].startswith(k) for k in lights):
                i=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; em.append((i,i.default_value)); i.default_value=0
    if world is not None: bg.inputs['Strength'].default_value=world
    im=s.render.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.color_depth='16'; im.exr_codec='DWAA' if not aux else 'ZIP'; s.render.filepath=f'/home/claude/bl/lay/{name}.exr'
    t=time.time(); bpy.ops.render.render(write_still=True); print('LAYER',name,f'{w}x{h}@{spp}',round(time.time()-t,1),'s',flush=True)
    bg.inputs['Strength'].default_value=w0
    for i,v in em: i.default_value=v
    for o,a,b in st: o.hide_render=a; o.is_holdout=b
def camjson(name):
    import json; s=bpy.context.scene; c=s.camera; bpy.context.view_layer.update(); json.dump({'m':[list(r) for r in c.matrix_world],'lens':c.data.lens,'sw':c.data.sensor_width,'shift':[c.data.shift_x,c.data.shift_y]},open(f'/home/claude/bl/lay/{name}.json','w'))

def glassm(name,col='#F4FBFF',ior=1.45,rough=0,dens=None,dcol='#8FD0E8'):
    """影が真っ黒にならないガラス"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); g=n.new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value=srgb(col); g.inputs['IOR'].default_value=ior; g.inputs['Roughness'].default_value=rough
    t=n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=tuple(.93*x for x in srgb(col)[:3])+(1,); lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMixShader'); ad=n.new('ShaderNodeMath'); ad.operation='MAXIMUM'; l.new(lp.outputs['Is Shadow Ray'],ad.inputs[0]); l.new(lp.outputs['Is Diffuse Ray'],ad.inputs[1]); l.new(ad.outputs[0],mx.inputs[0]); l.new(g.outputs[0],mx.inputs[1]); l.new(t.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    if dens: v=n.new('ShaderNodeVolumeAbsorption'); v.inputs[0].default_value=srgb(dcol); v.inputs[1].default_value=dens; l.new(v.outputs[0],o.inputs[1])
    return m
def emi(name,col,st):
    """明かり用の材料。名前は emi_明かり名"""
    m=mat('emi_'+name,'#000000',.6,emit=col,es=st); return m
def cloth(name,fn,nx,ny,m,loc=(0,0,0),rot=(0,0,0),thick=0):
    v=[];f=[]
    for j in range(ny+1):
        for i in range(nx+1): v.append(fn(i/nx,j/ny))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    o=mesh(name,v,f,m,loc=loc,rot=rot,smooth=True)
    if thick: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick; s.offset=0
    return o

def spl(P,n=12):
    """点をなめらかにつなぐ"""
    P=[V(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for k in range(n): t=k/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
