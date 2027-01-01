from hand import *
"""2-2: お風呂でボールを沈める両手。水面が z=0、単位m。奥に座る人の手"""
W=int(sys.argv[1]) if len(sys.argv)>1 else 640; spp=int(sys.argv[2]) if len(sys.argv)>2 else 16; h=W*9//16; s=reset(); bgn=s.world.node_tree.nodes['Background']
R=.105; C=V((0,0,-.285))
def S_(th,ph,q): th,ph=math.radians(th),math.radians(ph); return C+V((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)))*(R+q)
def pose(op=0.):
    """右側(+x)の手。op=0で押さえ、1で開いて離れる"""
    lf=.030*op; f=[];r=[]; B=[(42,12),(55,17),(68,17),(80,12)]; L=[(20,16,13),(23,18,14),(22,17,14),(18,13,12)]; dth=[6,3,1,-1]
    for i,((a,b),l,dt) in enumerate(zip(B,L,dth)):
        p=[S_(a,b,.0085+lf*.5)]; t,q=a,b
        for j,u in enumerate(l): t+=dt*(1+.6*j)*(1+.2*op); q-=u/max(.6,math.sin(math.radians(t))); p.append(S_(t,q,(.0092,.0084,.0072)[j]+lf*(.8+.9*(j+1)+.25*i)))
        f.append([tuple(x) for x in p]); w=(.0090,.0095,.0090,.0078)[i]; r.append([w*1.10,w*1.02,w*.95,w*.82])
    tb=[S_(41,58,.016+lf*.4),S_(30,36,.0135+lf*.8),S_(25,8,.0115+lf*1.4),S_(26,-22,.0095+lf*2.2)]; f.append([tuple(x) for x in tb]); r.append([.0158,.0130,.0115,.0092])
    w1=S_(47,82,.026+lf*.3); w2=S_(60,80,.026+lf*.3); el=V((.235,.47,.135)); d=(el-(w1+w2)/2).normalized()
    pal=[(S_(43,64,.017+lf*.35),S_(44,18,.0115+lf*.5),.0165,.0120),(S_(55,64,.017+lf*.35),S_(56,22,.0115+lf*.5),.0170,.0125),(S_(66,62,.016+lf*.35),S_(68,22,.0115+lf*.5),.0160,.0120),(S_(74,56,.014+lf*.35),S_(79,17,.0105+lf*.5),.0145,.0112),(S_(46,60,.018+lf*.35),w1,.0170,.0185),(S_(64,60,.018+lf*.35),w2,.0170,.0185),(w1,w1+d*.075,.0190,.0215),(w2,w2+d*.075,.0190,.0215),(w1+d*.07,el+V((.0,.0,.012)),.0215,.034),(w2+d*.07,el-V((.0,.0,.012)),.0215,.034)]
    J=dict(palm=[(tuple(a),tuple(b),x,y) for a,b,x,y in pal],f=f,r=r); return J
sk=skin(col='#C4967A'); nl=mat('nail','#D9AE98',.25,spec=.6)
def hands(tag,op):
    J=pose(op); o=handmesh(tag,J,k=.0095,res=.0014,m=sk,noise=.00015); n0=set(bpy.data.objects); nails(tag,J,nl)
    nn=[x for x in bpy.data.objects if x not in n0]
    for i,x in enumerate(nn):
        # 爪は、球の外側へ向けて置き直す
        a,b=V(J['f'][i][2]),V(J['f'][i][3]); bpy.data.objects.remove(x)
    for i,(f,r) in enumerate(zip(J['f'],J['r'])):
        a,b=V(f[2]),V(f[3]); u=(b-a).normalized(); n=(b-C).normalized(); n=(n-u*n.dot(u)).normalized(); s_=u.cross(n); c=a.lerp(b,.74)+n*r[3]*.86; w=r[3]*.78; L=r[3]*1.20; v=[];g=[]
        for y in range(9):
            for x in range(9): p=x/8*2-1;q=y/8*2-1; e=1 if q<.3 else math.sqrt(max(0,1-((q-.3)/.75)**2)); v.append(c+s_*p*w*e+u*q*L+n*(r[3]*.30*(1-(p*e)**2*1.6)-.0008*max(0,q)))
        for y in range(8):
            for x in range(8): k=y*9+x; g.append((k,k+1,k+10,k+9))
        mesh(tag,v,g,nl,smooth=True).modifiers.new('s','SOLIDIFY').thickness=.0006
    for x in [x for x in bpy.data.objects if x.name.startswith(tag)]:
        y=x.copy(); bpy.context.scene.collection.objects.link(y); y.matrix_world=Matrix.Diagonal((-1,1,1,1))@Matrix.Translation((0,.004,.003))@x.matrix_world
hands('hold',0.); hands('open',1.)
# ボール。赤と白の6枚はぎ
m=mat('ball','#C8201A',.24,spec=.5,coat=.5); n,l=nodes(m); tc=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sx.inputs[0]); at=n.new('ShaderNodeMath'); at.operation='ARCTAN2'; l.new(sx.outputs[1],at.inputs[0]); l.new(sx.outputs[0],at.inputs[1]); fr=n.new('ShaderNodeMath'); fr.operation='MULTIPLY_ADD'; fr.inputs[1].default_value=6/math.tau; fr.inputs[2].default_value=12.; l.new(at.outputs[0],fr.inputs[0]); md=n.new('ShaderNodeMath'); md.operation='FLOORED_MODULO'; md.inputs[1].default_value=2; l.new(fr.outputs[0],md.inputs[0]); gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=1; l.new(md.outputs[0],gt.inputs[0]); ab=n.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; l.new(sx.outputs[2],ab.inputs[0]); cp=n.new('ShaderNodeMath'); cp.operation='GREATER_THAN'; cp.inputs[1].default_value=.962; l.new(ab.outputs[0],cp.inputs[0]); mxm=n.new('ShaderNodeMath'); mxm.operation='MAXIMUM'; l.new(gt.outputs[0],mxm.inputs[0]); l.new(cp.outputs[0],mxm.inputs[1]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value=srgb('#C42018'); mx.inputs['B'].default_value=srgb('#E9E4DA'); l.new(mxm.outputs[0],mx.inputs['Factor']); l.new(mx.outputs['Result'],n['Principled BSDF'].inputs['Base Color'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=1.); b=bpy.context.object; b.name='ball'; b.data.materials.append(m); b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons)); b.matrix_world=Matrix.Translation(C)@Euler((math.radians(62),math.radians(24),math.radians(14))).to_matrix().to_4x4()@Matrix.Scale(R,4)
# 光: 水面の上の窓明かりと、浴槽の内側の照り返し
light('AREA','day',(-.25,.15,1.15),17,'#F2FAFF',.75,target=(0,0,-.3)); light('AREA','fill',(0,-1.1,-.10),2.6,'#BFE8EA',1.1,target=(0,0,-.28)); light('AREA','fill',(0,.2,-1.2),2.4,'#CDEDE8',1.1,target=(0,0,-.28))
camera((.045,-.70,-.335),(0,.02,-.172),25); camjson('bath')
a=lambda *k:[o for o in s.objects if o.type=='MESH' and not any(o.name.startswith(q) for q in k)]
rlay('bh_hold',W,h,spp,hide=['open'],aux=True); rlay('bh_open',W,h,spp,hide=['hold','ball'],aux=True); rlay('bh_ball',W,h,spp,hide=['open','hold'],aux=True)
# 水面に映る逆さまの像
for o in s.objects:
    if o.type=='MESH': o.matrix_world=Matrix.Diagonal((1,1,-1,1))@o.matrix_world
for o in s.objects:
    if o.type=='LIGHT': o.matrix_world=Matrix.Diagonal((1,1,-1,1))@o.matrix_world; o.rotation_euler=(V((0,0,.285))-o.location).to_track_quat('-Z','Y').to_euler()
rlay('bh_hold_m',W,h,max(8,spp//2),hide=['open']); rlay('bh_open_m',W,h,max(8,spp//2),hide=['hold','ball'])
