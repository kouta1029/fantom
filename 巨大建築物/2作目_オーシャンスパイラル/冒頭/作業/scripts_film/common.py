# 共通部品: 1単位=1m、水面はz=0、軸はx=y=0
import bpy,bmesh,math,random,os,sys
import numpy as np
from mathutils import Vector
pi=math.pi;HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/');SETS=HERE+'/sets_film/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);return bpy.context.scene
class V:                                  # 式でノードを組む小道具
    def __init__(s,g,k):s.g=g;s.k=k
    def _m(s,op,*a):return s.g.math(op,s,*a)
    def __add__(s,o):return s._m('ADD',o)
    __radd__=__add__
    def __sub__(s,o):return s._m('SUBTRACT',o)
    def __rsub__(s,o):return s.g.math('SUBTRACT',o,s)
    def __mul__(s,o):return s._m('MULTIPLY',o)
    __rmul__=__mul__
    def __truediv__(s,o):return s._m('DIVIDE',o)
    def __pow__(s,o):return s._m('POWER',o)
    def __neg__(s):return s*-1
    def exp(s):return s._m('EXPONENT')
    def abs(s):return s._m('ABSOLUTE')
    def mod(s,o):return s._m('FLOORED_MODULO',o)
    def floor(s):return s._m('FLOOR')
    def lt(s,o):return s._m('LESS_THAN',o)
    def gt(s,o):return s._m('GREATER_THAN',o)
    def max(s,o):return s._m('MAXIMUM',o)
    def min(s,o):return s._m('MINIMUM',o)
    def ss(s,a,b):
        n=s.g.n('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';s.g.put(n.inputs[0],s);n.inputs[1].default_value=a;n.inputs[2].default_value=b;return V(s.g,n.outputs[0])
class G:
    def __init__(s,nt):s.nt=nt
    def n(s,t):return s.nt.nodes.new(t)
    def put(s,i,v):
        if isinstance(v,V):s.nt.links.new(v.k,i)
        elif hasattr(v,'is_output'):s.nt.links.new(v,i)
        elif isinstance(v,tuple) and len(v)==3 and i.type=='RGBA':i.default_value=(*v,1)
        else:i.default_value=v
    def math(s,op,*a):
        n=s.n('ShaderNodeMath');n.operation=op
        for i,v in zip(n.inputs,a):s.put(i,v)
        return V(s,n.outputs[0])
    def geo(s,k):return s.n('ShaderNodeNewGeometry').outputs[k]
    def sep(s,v):
        n=s.n('ShaderNodeSeparateXYZ');s.put(n.inputs[0],v);return [V(s,o) for o in n.outputs]
    def xyz(s,x,y,z):
        n=s.n('ShaderNodeCombineXYZ')
        for i,v in zip(n.inputs,(x,y,z)):s.put(i,v)
        return n.outputs[0]
    def rgb(s,r,g,b):
        n=s.n('ShaderNodeCombineColor')
        for i,v in zip(n.inputs,(r,g,b)):s.put(i,v)
        return n.outputs[0]
    def vm(s,op,a,b=None):
        n=s.n('ShaderNodeVectorMath');n.operation=op;s.put(n.inputs[0],a)
        if b is not None:s.put(n.inputs[3 if op=='SCALE' else 1],b)
        return V(s,n.outputs['Value']) if op in('DOT_PRODUCT','LENGTH') else n.outputs[0]
    def noise(s,v,sc,det=3,rough=.5,dim='3D',w=None):
        n=s.n('ShaderNodeTexNoise');n.noise_dimensions=dim
        if v is not None:s.put(n.inputs['Vector'],v)
        if w is not None:s.put(n.inputs['W'],w)
        n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;return V(s,n.outputs[0])
    def rand(s,v):
        n=s.n('ShaderNodeTexWhiteNoise');s.put(n.inputs[0],v);return V(s,n.outputs[0])
    def mixc(s,f,a,b,op='MIX'):
        n=s.n('ShaderNodeMix');n.data_type='RGBA';n.blend_type=op;s.put(n.inputs[0],f);s.put(n.inputs[6],a);s.put(n.inputs[7],b);return n.outputs[2]
    def attr(s,name):
        n=s.n('ShaderNodeAttribute');n.attribute_name=name;return V(s,n.outputs['Fac'])
    def emis(s,c,st=1):
        n=s.n('ShaderNodeEmission');s.put(n.inputs[0],c);s.put(n.inputs[1],st);return n.outputs[0]
    def mixs(s,f,a,b):
        n=s.n('ShaderNodeMixShader');s.put(n.inputs[0],f);s.nt.links.new(a,n.inputs[1]);s.nt.links.new(b,n.inputs[2]);return n.outputs[0]
    def adds(s,a,b):
        n=s.n('ShaderNodeAddShader');s.nt.links.new(a,n.inputs[0]);s.nt.links.new(b,n.inputs[1]);return n.outputs[0]
def camz(g,dist=None):                    # 描く点から逆算したカメラの高さと視線
    I=g.sep(g.geo('Incoming'));P=g.sep(g.geo('Position'));d=V(g,g.n('ShaderNodeCameraData').outputs['View Distance'])
    return P[2]+I[2]*d,-I[2],d
VIS=300.                                  # 見通し(m)。大きさが伝わるよう、実際の海より澄ませている
def inscatter(g):                         # 水そのものの色。深いほど赤→緑→青の順に消える
    cz,dz,d=camz(g);z=(cz+dz*d.min(330.)).min(0.);D=-z
    mk=g.n('ShaderNodeValue');mk.name='濁り';mk.outputs[0].default_value=1.;mu=V(g,mk.outputs[0])*(1.-(D/-260.).exp())
    return g.rgb((D/-45.).exp()*.012+mu*.0022,(D/-125.).exp()*.105+mu*.0135,(D/-230.).exp()*.185+mu*.0185),cz,d
def water(g,sh):                          # 影の付いた面に、水の霞みを距離で重ねる
    c,cz,d=inscatter(g);f=(1.-(d/-VIS).exp())*cz.lt(.15)
    return g.mixs(f,sh,g.emis(c))
SUN=(-.44,.16,.883)                       # 水中での太陽の向き
def rays(g,T,cz):                         # 水中に差す光の筋
    dr=g.vm('SCALE',g.geo('Incoming'),-1.);s=Vector(SUN).normalized();u=s.cross(Vector((0,1,0))).normalized();v=s.cross(u);a=g.vm('DOT_PRODUCT',dr,tuple(s));x=g.vm('DOT_PRODUCT',dr,tuple(u));y=g.vm('DOT_PRODUCT',dr,tuple(v));L=((x*x+y*y)**.5)+1e-4
    n=g.noise(g.xyz(x/L*3.2,y/L*3.2,T*.22),1.6,3,.6).ss(.46,.80);n2=g.noise(g.xyz(x/L*8.,y/L*8.,T*.35+5.),1.6,2).ss(.42,.8);D=cz.min(0.);ray=(n*.75+n2*.45)*((a+.12).max(0.)**1.5)*(D/120.).exp()*1.15;gl=(a.max(0.)**7)*(D/110.).exp()
    return g.xyz(ray*.12+gl*.10,ray*.34+gl*.34,ray*.42+gl*.46)
def sunlit(g,c):                          # 太陽の届き方(深さ)
    z=g.sep(g.geo('Position'))[2].min(0.);t=g.rgb((z/60.).exp(),(z/190.).exp(),(z/330.).exp());return g.mixc(1.,c,t,'MULTIPLY')
def material(name,col=(.6,.6,.6),rough=.5,metal=0,emit=None,noise=.35,nsc=.05,deep=False,fn=None):
    # emit(g)->(色,強さ)  deep=Trueは灯りだけで照らす物(太陽の減衰を掛けない)
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();g=G(nt);b=g.n('ShaderNodeBsdfPrincipled');o=g.n('ShaderNodeOutputMaterial')
    c=fn(g) if fn else col
    if noise:
        k=g.noise(g.geo('Position'),nsc,6)*noise*1.6+(1-noise*.8);c=g.mixc(1.,c,g.rgb(k,k,k),'MULTIPLY')
    if deep is False:c=sunlit(g,c)
    elif deep is not True:c=g.mixc(deep,sunlit(g,c),c)
    g.put(b.inputs['Base Color'],c);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=.2
    if emit:
        e,s=emit(g);on=g.n('ShaderNodeValue');on.name='点灯';on.outputs[0].default_value=1.;s=V(g,on.outputs[0])*s;g.put(b.inputs['Emission Color'],e);g.put(b.inputs['Emission Strength'],s)
    nt.links.new(water(g,b.outputs[0]),o.inputs[0]);return m
def coll(n):
    c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
def mesh(name,v,f,mat,col,uv=None,smooth=False,attrs=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]);me.update()
    if uv is not None:
        l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    for k,a in (attrs or {}).items():
        t=me.attributes.new(k,'FLOAT','FACE' if len(a)==len(f) else 'POINT');t.data.foreach_set('value',np.asarray(a,np.float32))
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);me.materials.append(mat);col.objects.link(o);return o
class Soup:                               # 部品をひとつのメッシュに集める
    def __init__(s):s.v=[];s.f=[];s.r=[];s.n=0
    def add(s,v,f,r=None):
        v=np.asarray(v,float);s.v.append(v);s.f+=[tuple(i+s.n for i in q) for q in f];s.r+=[random.random() if r is None else r]*len(f);s.n+=len(v)
    def box(s,c,d,rot=0,r=None,tilt=None):
        a=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*d;ca,sa=math.cos(rot),math.sin(rot)
        a=a@np.array([[ca,sa,0],[-sa,ca,0],[0,0,1]])+c;s.add(a,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],r)
    def rod(s,a,b,w,n=6,r=None):
        a,b=np.array(a,float),np.array(b,float);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0));u/=np.linalg.norm(u);q=np.cross(d,u);t=np.arange(n)*2*pi/n
        c=(np.cos(t)[:,None]*u+np.sin(t)[:,None]*q)*w;s.add(np.vstack([a+c,b+c]),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],r)
    def disc(s,z,r0,r1,h,n=96,r=None):     # 穴あきの円盤
        t=np.arange(n)*2*pi/n;C=np.c_[np.cos(t),np.sin(t)];L=[np.c_[C*q,np.full(n,zz)] for q,zz in((r1,z),(r1,z+h),(r0,z+h),(r0,z))]
        s.add(np.vstack(L),[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)],r)
    def obj(s,name,mat,col,smooth=False):return mesh(name,np.vstack(s.v),s.f,mat,col,None,smooth,{'rnd':s.r})
def light(col,loc,e,c=(1,1,1),size=5,cut=None,shadow=False,kind='POINT'):
    l=bpy.data.lights.new('灯り',kind);l.energy=e;l.color=c;l.shadow_soft_size=size;l.use_shadow=shadow
    if cut:l.use_custom_distance=True;l.cutoff_distance=cut
    o=bpy.data.objects.new('灯り',l);o.location=loc;col.objects.link(o);return o
def save(name):
    os.makedirs(SETS,exist_ok=True);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=SETS+name+'.blend',compress=True,relative_remap=True)
    import glob
