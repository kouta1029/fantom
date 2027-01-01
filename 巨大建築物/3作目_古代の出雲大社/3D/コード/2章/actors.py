"""軍手の手と刷毛、両手を広げる人。丸い部品を溶かして1つの面にする"""
from pit import *
def fuse(name,caps,vox,mat,it=6,balls=()):
    import bmesh; bm=bmesh.new()
    for a,b,r0,r1 in caps:
        a,b=V(a),V(b); d=b-a; L_=d.length; q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); n=max(2,int(L_/(min(r0,r1)*.35)))
        bmesh.ops.create_cone(bm,cap_ends=True,segments=20,radius1=r0,radius2=r1,depth=L_,matrix=Matrix.Translation((a+b)/2)@q)
        for p,r in((a,r0),(b,r1)): bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r,matrix=Matrix.Translation(p))
    for p,sx in balls: bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1,matrix=Matrix.Translation(p)@Matrix.Diagonal((*sx,1)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True; m=o.modifiers.new('s','SMOOTH'); m.iterations=it; m.factor=.5; return o
def cloth(name,c1,c2,sc,st=.4,rough=.9,knit=0):
    m=flat(name,c1,rough,0,sc,st,c2,0.)
    if knit:
        n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); w=n.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=knit; w.inputs['Distortion'].default_value=1.; l.new(tc.outputs['Object'],w.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.0015; l.new(w.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def brushhand():
    """原点=毛先。柄は+zへ少し後ろに傾く。まとめ役の空を返す"""
    E=bpy.data.objects.new('手',None); S.collection.objects.link(E); ob=[]
    # 刷毛: 平たい木の柄、金具、毛
    wd=B('刷毛の柄',flat('刷毛の柄','#A9824F',.45,0,25,.2,'#8A6435')); wd.box((0,0,.115),(.075,.017,.05),bev=.006); wd.box((0,0,.20),(.030,.015,.15),bev=.006); ob.append(wd.done()); fe=B('金具',flat('金具','#8D8A80',.35,.8)); fe.box((0,0,.078),(.082,.021,.032),bev=.003); ob.append(fe.done())
    r=np.random.default_rng(3); v=[];f=[]
    for i in range(2600):
        x,y=r.uniform(-.039,.039),r.uniform(-.009,.009); q=1.18; t=np.array([x*q+r.normal(0,.003),y*2.0+r.normal(0,.003),r.uniform(-.004,.006)]); a=np.array([x,y,.066]); an=r.uniform(0,3.14); w=np.array([math.cos(an),math.sin(an),0])*.0006; o=len(v); mi=(a+t)/2+np.array([0,-.004,0]); v+=[a-w,a+w,mi+w,mi-w,t]; f+=[(o,o+1,o+2,o+3),(o+3,o+2,o+4)]
    me=bpy.data.meshes.new('毛'); me.from_pydata([tuple(p) for p in v],[],f); me.materials.append(flat('毛','#2E2118',.6,0,60,.2,'#6B5236')); o=bpy.data.objects.new('毛',me); S.collection.objects.link(o); ob.append(o)
    # 手: 柄を上から包む。甲は-y側(カメラ側)
    c=[]; J=lambda *p:[(p[i],p[i+1],.0105,.0100) for i in range(len(p)-1)]
    for i in range(4):
        z=.150+.0225*i; k=(0,.004,.003,-.004)[i]; c+=J((.046,-.030,z+.004),(.018+k,-.034,z),(-.024+k,-.024,z-.001),(-.034+k,.002,z-.003),(-.012,.021,z-.004))
    c+=[((.046,.004,.150),(.024,.028,.128),.013,.012),((.024,.028,.128),(-.004,.026,.108),.0115,.0105)]
    c+=[((.054,-.012,.155),(.060,-.008,.228),.021,.022),((.050,-.022,.160),(.056,-.022,.222),.017,.017),((.062,-.010,.20),(.108,-.006,.275),.026,.027)]
    ob.append(fuse('軍手',c,.0022,cloth('軍手','#B9B3A3','#8E8572',14,.35,.95,170),5))
    sl=[((.104,-.006,.268),(.128,-.004,.305),.034,.040),((.128,-.004,.305),(.40,.02,.68),.042,.058),((.40,.02,.68),(.62,.05,1.02),.060,.075)]; ob.append(fuse('袖',sl,.006,cloth('作業着','#4D5A60','#38434A',16,.8),4))
    for o in ob: o.parent=E
    return E
def person(pose='spread'):
    """南の柱を向いて(顔は-y)、両手を広げる。足元が原点。身長1.70、指先まで1.70"""
    hnd=lambda s:(s*.13,-.42,1.02) if pose=='shovel' and s<0 else (.02,-.40,.80) if pose=='shovel' else (s*.27,-.06,.80)
    ARM=lambda s:[((s*.20,.01,1.33),(s*.27,.03,1.08) if pose!='shovel' else (s*.26,-.12,1.10),.074,.056),((s*.27,.03,1.08) if pose!='shovel' else (s*.26,-.12,1.10),hnd(s),.055,.042)]
    c=[]
    for s in(-1,1):
        c+=[((s*.105,0,.88),(s*.125,-.01,.48),.095,.068),((s*.125,-.01,.48),(s*.135,.02,.11),.070,.055),((s*.135,.02,.05),(s*.150,-.13,.035),.052,.042)]
    pants=fuse('ズボン',c+[((-.07,.01,.90),(.07,.01,.90),.112,.112)],.012,cloth('ズボン','#23262C','#15171B',9,.35),14)
    c=[((-.06,.01,z),(.06,.01,z),r_,r_) for z,r_ in((.90,.122),(.95,.124),(1.0,.125),(1.07,.127),(1.14,.127),(1.21,.129))]+[((-.095,.01,1.28),(.095,.01,1.28),.122,.122),((0,.01,1.34),(0,.0,1.43),.085,.060)]
    for s in(-1,1): c+=ARM(s)+[((s*.11,.01,1.325),(s*.20,.01,1.33),.092,.076)] if pose!='spread' else [((s*.11,.01,1.325),(s*.20,.01,1.35),.092,.074),((s*.20,.01,1.35),(s*.45,.02,1.335),.072,.056),((s*.45,.02,1.335),(s*.67,0,1.35),.056,.041)]
    top=fuse('上着',c,.012,cloth('上着','#7C8A8C','#5F6C70',5,.35),14)
    sk=flat('肌','#A9795B',.6,fm=0.); c=[]
    for s in(-1,1):
        if pose!='spread': h_=V(hnd(s)); c+=[(h_,h_+V((0,-.01,-.09)),.040,.032)]; continue
        c+=[((s*.66,0,1.35),(s*.745,-.005,1.352),.027,.032)]; 
        for i in range(4): c.append(((s*.75,-.026+.017*i,1.352),(s*(.85-.012*abs(i-1.3)),-.034+.021*i,1.350),.010,.008))
        c.append(((s*.70,-.02,1.355),(s*.765,-.075,1.36),.012,.009))
    hd=fuse('手と頭',c+[((0,0,1.42),(0,-.005,1.52),.052,.055)],.005,sk,3,[((0,-.01,1.575),(.078,.094,.112))]); hair=fuse('髪',[],.008,flat('髪','#1E1A18',.6,fm=0.),2,[((0,.012,1.582),(.084,.092,.108))])
    he=fuse('ヘルメット',[],.007,flat('ヘルメット','#D9D6CC',.3),2,[((0,.0,1.605),(.112,.132,.098))]); br=fuse('つば',[],.006,he.data.materials[0],1,[((0,-.012,1.595),(.122,.158,.012))])
    bt=fuse('長靴',[((q*.128,.0,.34),(q*.135,.02,.10),.078,.066) for q in(-1,1)]+[((q*.135,.03,.05),(q*.150,-.14,.04),.058,.048) for q in(-1,1)],.010,flat('長靴','#16181A',.45,fm=0.),6); E=bpy.data.objects.new('人',None); S.collection.objects.link(E)
    if pose=='shovel': q=B('スコップ',flat('スコップ','#6A5136',.6)); q.log((-.16,-.43,1.08),(.10,-.40,.18),.016,.016,10,1); q.box((.12,-.398,.06),(.21,.02,.28),0,-.28); q.done().parent=E
    for o in(bt,pants,top,hd,hair,he,br): o.parent=E
    return E
