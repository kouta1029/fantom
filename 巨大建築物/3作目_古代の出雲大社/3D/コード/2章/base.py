"""質感、霧、空、日、カメラ、形をまとめて作る道具"""
import bpy,math,random,sys,os,time
import numpy as np
from mathutils import Vector as V,Matrix
R=random.Random(4); NR=np.random.default_rng(4)
FL=30.4; NS=170; TR=109/170; RI=FL/NS; Y1=-8.6; Y0=Y1-109   # 床の高さ30.4m、170段、109m
def deckz(y): return min(FL,max(0,(y-Y0)/109*FL))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'
c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=0; c.transparent_max_bounces=4; c.caustics_reflective=c.caustics_refractive=False
c.sample_clamp_indirect=4; c.use_adaptive_sampling=True; c.adaptive_threshold=.1; c.adaptive_min_samples=6; S.render.use_persistent_data=True; S.view_settings.view_transform='Standard'
S.render.fps=24
SUN=V((math.cos(math.radians(-20))*math.cos(math.radians(10.5)),math.sin(math.radians(-20))*math.cos(math.radians(10.5)),math.sin(math.radians(10.5)))).normalized()  # 右うしろ(南東)からの朝日
def lin(h): h=h.lstrip('#'); return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in[int(h[i:i+2],16)/255 for i in(0,2,4)])+(1,)
# ---- 霧: 高さで薄くなる霧を、視線に沿って解いて、カメラから見える面にだけ混ぜる ----
g=bpy.data.node_groups.new('Fog','ShaderNodeTree'); N=g.nodes; L=g.links
for n,t in(('Dist','NodeSocketFloat'),('Pos','NodeSocketVector')): g.interface.new_socket(n,in_out='INPUT',socket_type=t)
for n,t in(('Fac','NodeSocketFloat'),('Color','NodeSocketColor')): g.interface.new_socket(n,in_out='OUTPUT',socket_type=t)
gi=N.new('NodeGroupInput'); go=N.new('NodeGroupOutput')
def val(name,v): n=N.new('ShaderNodeValue'); n.name=name; n.outputs[0].default_value=v; return n.outputs[0]
def M(op,a,b=None,c_=None,clamp=False):
    n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,x in enumerate((a,b,c_)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L.new(x,n.inputs[i])
    return n.outputs[0]
def VM(op,a,b=None,s=None):
    n=N.new('ShaderNodeVectorMath'); n.operation=op
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(tuple,V)): n.inputs[i].default_value=tuple(x)
        else: L.new(x,n.inputs[i])
    if s is not None:
        if isinstance(s,(int,float)): n.inputs['Scale'].default_value=s
        else: L.new(s,n.inputs['Scale'])
    return n.outputs['Value'] if op=='DOT_PRODUCT' else n.outputs[0]
den=val('den',.03); hh=val('hh',9.); base=val('base',.0006); cz=val('camz',10.); glow=val('glow',1.); tm=val('tm',0.); nz=val('nz',1.); zb=val('zb',0.)
cam=N.new('ShaderNodeCombineXYZ'); cam.name='cam'
d=M('MINIMUM',gi.outputs['Dist'],6000.); dr=VM('NORMALIZE',VM('SUBTRACT',gi.outputs['Pos'],cam.outputs[0]))
sp=N.new('ShaderNodeSeparateXYZ'); L.new(dr,sp.inputs[0]); dz=sp.outputs['Z']
# むら: 視線の3か所で雑音を拾う
acc=None
for f,w in((5.,.34),(16.,.33),(46.,.33)):
    t=M('MINIMUM',d,f); p=VM('ADD',cam.outputs[0],VM('SCALE',dr,s=t)); q=N.new('ShaderNodeCombineXYZ'); L.new(M('MULTIPLY',tm,.9),q.inputs[0]); L.new(M('MULTIPLY',tm,-.25),q.inputs[2]); p=VM('ADD',p,q.outputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value={5.:.22,16.:.085,46.:.034}[f]; n.inputs['Detail'].default_value=1; L.new(p,n.inputs['Vector']); x=M('MULTIPLY',M('SUBTRACT',n.outputs[0],.5),w*4.2); acc=x if acc is None else M('ADD',acc,x)
mod=M('MAXIMUM',M('ADD',1.,M('MULTIPLY',acc,nz)),.12)
k=M('DIVIDE',dz,hh); ka=M('MULTIPLY',k,d); kk=M('ADD',ka,M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',ka),1e-3),2e-3))
ex=M('EXPONENT',M('MULTIPLY',-1.,M('MINIMUM',M('MAXIMUM',kk,-30.),60.)))
I=M('MULTIPLY',M('DIVIDE',M('SUBTRACT',1.,ex),kk),d); od=M('MULTIPLY',M('MULTIPLY',den,M('EXPONENT',M('DIVIDE',M('MULTIPLY',-1.,M('SUBTRACT',cz,zb)),hh))),I)
od=M('ADD',M('MULTIPLY',od,mod),M('MULTIPLY',base,d)); fac=M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',-1.,M('MINIMUM',od,50.))),clamp=True); L.new(fac,go.inputs['Fac'])
mu=M('MAXIMUM',VM('DOT_PRODUCT',dr,SUN),0.); ph=M('MULTIPLY',glow,M('ADD',M('MULTIPLY',M('POWER',mu,5.),.55),M('MULTIPLY',M('POWER',mu,60.),1.3)))
def mixc(a,b,f):
    n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.inputs['A'].default_value=a
    if isinstance(b,tuple): n.inputs['B'].default_value=b
    L.new(f,n.inputs['Factor']); return n
m1=mixc(lin('#8C9A9C'),lin('#C2C6BE'),M('ADD',.5,M('MULTIPLY',dz,1.2),clamp=True)); m1.name='fogc'
a=N.new('ShaderNodeVectorMath'); a.operation='SCALE'; a.inputs[0].default_value=lin('#FFC98A')[:3]; L.new(ph,a.inputs['Scale']); L.new(VM('ADD',m1.outputs['Result'],a.outputs[0]),go.inputs['Color'])
def setfog(cam_loc,**k):
    q=g.nodes['cam'].inputs
    for i in range(3): q[i].default_value=cam_loc[i]
    g.nodes['camz'].outputs[0].default_value=cam_loc[2]
    for a_,b_ in k.items(): g.nodes[a_].outputs[0].default_value=b_
def fogged(m,mul=1.):
    n,l=m.node_tree.nodes,m.node_tree.links; o=n['Material Output']; s=o.inputs['Surface'].links[0].from_socket; G=n.new('ShaderNodeGroup'); G.node_tree=g; ca=n.new('ShaderNodeCameraData'); ge=n.new('ShaderNodeNewGeometry'); l.new(ca.outputs['View Distance'],G.inputs['Dist']); l.new(ge.outputs['Position'],G.inputs['Pos'])
    e=n.new('ShaderNodeEmission'); l.new(G.outputs['Color'],e.inputs[0]); lp=n.new('ShaderNodeLightPath'); x=n.new('ShaderNodeMixShader'); fm=n.new('ShaderNodeMath'); fm.operation='MULTIPLY'; fm.inputs[1].default_value=mul; l.new(G.outputs['Fac'],fm.inputs[0]); l.new(fm.outputs[0],x.inputs[0]); l.new(s,x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); x2=n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Camera Ray'],x2.inputs[0]); l.new(s,x2.inputs[1]); l.new(x.outputs[0],x2.inputs[2]); l.new(x2.outputs[0],o.inputs['Surface']); return m
# ---- 質感 ----
def wood(name,c1,c2,axis,rough=.62,sc=1.,wet=0.,bs=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); oi=n.new('ShaderNodeObjectInfo'); at=n.new('ShaderNodeAttribute'); at.attribute_name='rnd'
    mp=n.new('ShaderNodeMapping'); s=[9*sc]*3; s[axis]=.55*sc; mp.inputs['Scale'].default_value=s; ad=n.new('ShaderNodeVectorMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=(37,53,71); l.new(at.outputs['Fac'],ad.inputs[0]); l.new(tc.outputs['Object'],ad.inputs[2]); l.new(ad.outputs[0],mp.inputs['Vector'])
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.; t.inputs['Detail'].default_value=4; t.inputs['Roughness'].default_value=.68; t.inputs['Distortion'].default_value=.5; l.new(mp.outputs[0],t.inputs['Vector'])
    t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=.55; t2.inputs['Detail'].default_value=5; l.new(ad.outputs[0],t2.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.70; r.color_ramp.elements[0].color=lin(c1); r.color_ramp.elements[1].color=lin(c2); l.new(t.outputs[0],r.inputs[0])
    hv=n.new('ShaderNodeHueSaturation'); mv=n.new('ShaderNodeMath'); mv.operation='MULTIPLY_ADD'; mv.inputs[1].default_value=.7; mv.inputs[2].default_value=.62; l.new(at.outputs['Fac'],mv.inputs[0]); mv2=n.new('ShaderNodeMath'); mv2.operation='MULTIPLY'; l.new(mv.outputs[0],mv2.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.62; mr.inputs['To Max'].default_value=1.2; l.new(t2.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],mv2.inputs[1]); l.new(mv2.outputs[0],hv.inputs['Value']); l.new(r.outputs[0],hv.inputs['Color']); l.new(hv.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bs; bp.inputs['Distance'].default_value=.03; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    rr=n.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value=.35; rr.inputs['From Max'].default_value=.65; rr.inputs['To Min'].default_value=rough-wet; rr.inputs['To Max'].default_value=rough+.12; l.new(t2.outputs[0],rr.inputs['Value']); l.new(rr.outputs[0],b.inputs['Roughness']); return fogged(m)
WX=wood('板','#2E231A','#7A6048',0,.55,1.,.26,.55); WY=wood('桁','#33271D','#80664C',1); WZ=wood('柱','#3A2A1E','#8E6E50',2,.66,.8,.1,.6)
def flat(name,col,rough=.8,metal=0,ns=0,nst=.3,c2=None,fm=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if ns:
        tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=ns; t.inputs['Detail'].default_value=4; l.new(tc.outputs['Object'],t.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=nst; bp.inputs['Distance'].default_value=.1; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
        if c2: r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65; r.color_ramp.elements[0].color=lin(col); r.color_ramp.elements[1].color=lin(c2); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
    return fogged(m,fm)
IRON=flat('鉄','#1B1A19',.5,.6,3,.5); GR=flat('地面','#141A0E',.95,0,.25,.6,'#2B2E1A'); BARK=flat('幹','#2A1D15',.9,0,2.5,.8,'#4A3527')
# 茅: 流れに沿った細い筋
def thatch():
    m=bpy.data.materials.new('茅'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.9; uv=n.new('ShaderNodeAttribute'); uv.attribute_name='sl'; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26,1.3,1); l.new(uv.outputs['Vector'],mp.inputs['Vector']); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.; t.inputs['Detail'].default_value=4; t.inputs['Roughness'].default_value=.75; l.new(mp.outputs[0],t.inputs['Vector']); t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=.5; t2.inputs['Detail'].default_value=5; l.new(uv.outputs['Vector'],t2.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=lin('#2A2219'); r.color_ramp.elements[1].color=lin('#8A7450'); l.new(t.outputs[0],r.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MIX'; mx.inputs['B'].default_value=lin('#3F4526'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.5; mr.inputs['From Max'].default_value=.75; mr.inputs['To Max'].default_value=.6; l.new(t2.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],mx.inputs['Factor']); l.new(r.outputs[0],mx.inputs['A']); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.12; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return fogged(m)
TH=thatch()
# ---- 形をまとめて作る(材ごとに1つの網) ----
class B:
    def __init__(s,name,mat): s.n=name;s.m=mat;s.v=[];s.f=[];s.r=[];s.sm=[]
    def add(s,v,f,r=None,sm=False):
        o=len(s.v); r=R.random() if r is None else r; s.v+=[tuple(x) for x in v]; s.r+=[r]*len(v); s.f+=[tuple(o+i for i in q) for q in f]; s.sm+=[sm]*len(f)
    def box(s,c,sz,rx=0,ry=0,rz=0,bev=.025):
        x,y,z=[a/2 for a in sz]; e=min(bev,x*.4,y*.4,z*.4); Mx=Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X'); v=[]
        # 面取りした箱: 8隅 x 3点
        for sx in(-1,1):
            for sy in(-1,1):
                for sz_ in(-1,1): v+=[(sx*(x-e),sy*(y-e),sz_*z),(sx*(x-e),sy*y,sz_*(z-e)),(sx*x,sy*(y-e),sz_*(z-e))]
        i=lambda a,b,c_,k:(a*4+b*2+c_)*3+k; f=[(i(0,0,1,0),i(1,0,1,0),i(1,1,1,0),i(0,1,1,0)),(i(0,0,0,0),i(0,1,0,0),i(1,1,0,0),i(1,0,0,0)),(i(0,0,0,1),i(1,0,0,1),i(1,0,1,1),i(0,0,1,1)),(i(0,1,0,1),i(0,1,1,1),i(1,1,1,1),i(1,1,0,1)),(i(0,0,0,2),i(0,0,1,2),i(0,1,1,2),i(0,1,0,2)),(i(1,0,0,2),i(1,1,0,2),i(1,1,1,2),i(1,0,1,2))]
        for a in(0,1):
            for b in(0,1): f+=[(i(a,b,0,1),i(a,b,1,1),i(a,b,1,2),i(a,b,0,2)),(i(0,a,b,0),i(1,a,b,0),i(1,a,b,1),i(0,a,b,1)),(i(a,0,b,0),i(a,1,b,0),i(a,1,b,2),i(a,0,b,2))]
            for b in(0,1):
                for q in(0,1): f.append((i(a,b,q,0),i(a,b,q,1),i(a,b,q,2)))
        s.add([Mx@V(p) for p in v],f)
    def log(s,a,b,r0,r1=None,n=20,seg=6,wob=.02):
        a,b=V(a),V(b); r1=r0 if r1 is None else r1; z=(b-a).normalized(); x=z.orthogonal().normalized(); y=z.cross(x); v=[];f=[]; ph=[R.random()*6.28 for _ in range(4)]
        for j in range(seg+1):
            t=j/seg; c=a+(b-a)*t; r=r0+(r1-r0)*t
            for i in range(n): q=i/n*math.tau; rr=r*(1+wob*(math.sin(3*q+ph[0]+t*3)+.6*math.sin(5*q+ph[1]-t*5)+.5*math.sin(t*9+ph[2]))); v.append(c+(x*math.cos(q)+y*math.sin(q))*rr)
        for j in range(seg):
            for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
        o=R.random(); s.add(v,f,o,True); s.add(v[-n:],[tuple(range(n))],o); s.add(v[:n],[tuple(reversed(range(n)))],o)
    def done(s):
        me=bpy.data.meshes.new(s.n); me.from_pydata(s.v,[],s.f); a=me.attributes.new('rnd','FLOAT','POINT'); a.data.foreach_set('value',s.r); me.polygons.foreach_set('use_smooth',s.sm); me.materials.append(s.m); me.update(); o=bpy.data.objects.new(s.n,me); S.collection.objects.link(o); return o
from mathutils import noise as MN
# ---- 杉 ----
def leafmat():
    m=bpy.data.materials.new('杉の葉'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.7; at=n.new('ShaderNodeAttribute'); at.attribute_name='rnd'; oi=n.new('ShaderNodeObjectInfo'); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=lin('#101C10'); r.color_ramp.elements[1].color=lin('#3C5226'); ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.7; mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.35; l.new(oi.outputs['Random'],mu.inputs[0]); l.new(at.outputs['Fac'],ad.inputs[0]); l.new(mu.outputs[0],ad.inputs[2]); l.new(ad.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); return fogged(m)
LF=leafmat()
def cedar(k,H,nt,rows,seg):
    """円錐形の杉。枝のかたまりでふくらむ芯と、その表面から出る葉"""
    r=np.random.default_rng(k); v=[];f=[];q=[];mi=[]; z0=.20+.10*r.random(); Rm=H*.125*r.uniform(.9,1.12)
    n=8
    for j in range(5):
        t=j/4*.9
        for i in range(n): a=i/n*math.tau; rr=.40*(1-t)+.03; v.append((rr*math.cos(a),rr*math.sin(a),t*H-.4)); q.append(.5)
    for j in range(4):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); mi.append(0)
    nb=int(H*7); bt=(np.arange(nb)+.5)/nb; ba=np.arange(nb)*2.399+r.normal(0,.25,nb); bs=r.uniform(.6,1.15,nb)
    def rad(t,a):
        """t:0が樹冠の下、1が先。枝の先でふくらみ、下側はくぼむ"""
        base=Rm*(1-t)**.82*(1-.35*np.exp(-t*16)); w=np.maximum(.030,.055*(1-t)); da=np.angle(np.exp(1j*(a-ba))); dt=(t-bt)*(1-z0)
        g=np.where(dt<0,np.exp(-(dt/.030)**2),np.exp(-(dt/.014)**2)); lump=np.max(bs*g*np.exp(-(da/.42)**2)); return base*(.52+.52*lump)+.05,lump
    o=len(v)
    for j in range(rows+1):
        t=(j/rows)
        for i in range(seg):
            a=(i+.5*(j%2))/seg*math.tau; R_,lu=rad(t,a); v.append((R_*math.cos(a),R_*math.sin(a),(z0+(1-z0)*t)*H-.22*R_)); q.append(float(np.clip(.05+.42*lu,0,1)))
    for j in range(rows):
        for i in range(seg): i2=(i+1)%seg; f.append((o+j*seg+i,o+j*seg+i2,o+(j+1)*seg+i2,o+(j+1)*seg+i)); mi.append(1)
    for i in range(nt):
        t=1-math.sqrt(1-r.random()*.995); b_=int(np.clip(t*nb+r.normal(0,1.2),0,nb-1)); a=ba[b_]+r.normal(0,.30); t=float(np.clip(bt[b_]+r.normal(-.008,.012),0,.995)); R_,lu=rad(t,a); d=np.array([math.cos(a),math.sin(a),0]); sd=np.array([-d[1],d[0],0]); p=d*R_*r.uniform(.82,1.)+np.array([0,0,(z0+(1-z0)*t)*H-.22*R_]); w=r.uniform(.22,.46)*(.55+.6*(1-t))
        ax=d*r.uniform(.5,1)+sd*r.normal(0,.45)+np.array([0,0,r.normal(-.15,.35)+.5*t]); ax=ax/np.linalg.norm(ax)*w; e=np.cross(ax,r.normal(0,1,3)); e=e/np.linalg.norm(e)*w*.24; o=len(v); v.extend([p-e,p+e,p+ax]); c_=float(np.clip(.28+.45*lu+r.normal(0,.16),0,1)); q.extend([c_*.7,c_*.7,min(1,c_*1.25)]); f.append((o,o+1,o+2)); mi.append(1)
    me=bpy.data.meshes.new(f'杉{k}'); me.from_pydata([tuple(x) for x in v],[],f); at=me.attributes.new('rnd','FLOAT','POINT'); at.data.foreach_set('value',q); me.materials.append(BARK); me.materials.append(LF); me.polygons.foreach_set('material_index',mi); me.update(); return me
# ---- 空と日 ----
w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; n,l=w.node_tree.nodes,w.node_tree.links; bg=n['Background']; tc=n.new('ShaderNodeTexCoord'); se=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],se.inputs[0]); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.0; e[0].color=lin('#F2DFC0'); e[1].position=.55; e[1].color=lin('#86A2B6'); x_=e.new(.14); x_.color=lin('#DADBD0'); l.new(se.outputs['Z'],r.inputs[0])
cn=n.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=2.2; cn.inputs['Detail'].default_value=4; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,4.5); l.new(tc.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],cn.inputs['Vector']); cr=n.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value=.45; cr.inputs['From Max'].default_value=.72; cr.inputs['To Max'].default_value=.55; l.new(cn.outputs[0],cr.inputs['Value']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(cr.outputs[0],mx.inputs['Factor']); l.new(r.outputs[0],mx.inputs['A']); mx.inputs['B'].default_value=lin('#F0E2CC')
G=n.new('ShaderNodeGroup'); G.node_tree=g; G.inputs['Dist'].default_value=6000; va=n.new('ShaderNodeVectorMath'); va.operation='MULTIPLY_ADD'; va.inputs[1].default_value=(6000,)*3; cb=n.new('ShaderNodeCombineXYZ'); cb.name='wcam'; l.new(tc.outputs['Generated'],va.inputs[0]); l.new(cb.outputs[0],va.inputs[2]); l.new(va.outputs[0],G.inputs['Pos']); m2=n.new('ShaderNodeMix'); m2.data_type='RGBA'; lp=n.new('ShaderNodeLightPath'); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(lp.outputs['Is Camera Ray'],mm.inputs[0]); l.new(G.outputs['Fac'],mm.inputs[1]); l.new(mm.outputs[0],m2.inputs['Factor']); l.new(mx.outputs['Result'],m2.inputs['A']); l.new(G.outputs['Color'],m2.inputs['B']); l.new(m2.outputs['Result'],bg.inputs[0]); bg.inputs[1].default_value=1.15; w.cycles.sampling_method='NONE'
sl_=bpy.data.lights.new('日','SUN'); sl_.energy=4.; sl_.angle=math.radians(1.2); sl_.color=lin('#FFD3A0')[:3]; so=bpy.data.objects.new('日',sl_); S.collection.objects.link(so); so.rotation_euler=SUN.to_track_quat('Z','Y').to_euler()
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); S.collection.objects.link(co); S.camera=co; cd.clip_end=30000; cd.clip_start=.05; cd.sensor_width=36
