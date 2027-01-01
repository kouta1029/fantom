from common import *
# 朝の大窓(3-1ほか)。一辺50mの三角の窓。内側へ25度たおれた壁
TILT=math.radians(22); U=V((1,0,0)); W_=V((0,-math.sin(TILT),math.cos(TILT))); NRM=V((0,math.cos(TILT),math.sin(TILT)))
S=50; HH=S*math.sqrt(3)/2
def pt(u,v,d=0,y0=0): return U*u+W_*v+NRM*d+V((0,y0,0))
def world(top='#8FE6F2',mid='#1C86AE',low='#05263F',bot='#020C18',st=1.0,rays=.55):
    w=bpy.context.scene.world; n,l=w.node_tree.nodes,w.node_tree.links; n.clear(); out=n.new('ShaderNodeOutputWorld'); bg=n.new('ShaderNodeBackground'); l.new(bg.outputs[0],out.inputs[0]); bg.inputs['Strength'].default_value=st
    tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); r=n.new('ShaderNodeValToRGB'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.6; mr.inputs['From Max'].default_value=1; l.new(sp.outputs['Z'],mr.inputs['Value']); l.new(mr.outputs[0],r.inputs[0])
    e=r.color_ramp.elements; e[0].position=0; e[0].color=srgb(bot); e[1].position=1; e[1].color=srgb(top); a=e.new(.36); a.color=srgb(low); b=e.new(.66); b.color=srgb(mid)
    # 光の筋: 太陽の位置へ向かって集まる帯
    at=n.new('ShaderNodeMath'); at.operation='DIVIDE'; zz=n.new('ShaderNodeMath'); zz.operation='SUBTRACT'; zz.inputs[0].default_value=1.18; l.new(sp.outputs['Z'],zz.inputs[1]); l.new(sp.outputs['X'],at.inputs[0]); l.new(zz.outputs[0],at.inputs[1])
    ns=n.new('ShaderNodeTexNoise'); ns.noise_dimensions='1D'; ns.inputs['Scale'].default_value=7; ns.inputs['Detail'].default_value=3; l.new(at.outputs[0],ns.inputs['W']); rr=n.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value=.45; rr.inputs['From Max'].default_value=.78; rr.interpolation_type='SMOOTHSTEP'; l.new(ns.outputs['Fac'],rr.inputs['Value'])
    up=n.new('ShaderNodeMapRange'); up.inputs['From Min'].default_value=.02; up.inputs['From Max'].default_value=.75; l.new(sp.outputs['Z'],up.inputs['Value']); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(rr.outputs[0],mu.inputs[0]); l.new(up.outputs[0],mu.inputs[1]); mu2=n.new('ShaderNodeMath'); mu2.operation='MULTIPLY'; mu2.inputs[1].default_value=rays; l.new(mu.outputs[0],mu2.inputs[0])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='ADD'; mx.inputs['B'].default_value=srgb('#9BEAF5'); l.new(mu2.outputs[0],mx.inputs['Factor']); l.new(r.outputs[0],mx.inputs['A']); l.new(mx.outputs['Result'],bg.inputs['Color'])
def lattice(rows=2,cols=2,glass=True,ribs=True,bw=2.6,bd=3.4,y0=0,z0=-1.35):
    fr=bump(mat('frame','#8A969B',.6),1.2,8,.35,.05,col_var=.25); rb=mat('rib','#BFE6EE',.25,trans=.0,alpha=.55); gl=mat('glass','#D6F4FA',.02,trans=0,alpha=.06,spec=.6)
    vs={}
    def vert(i,j): return pt((i+(j%2)*.5)*S,j*HH,0,y0)+V((0,0,z0))
    E=set(); T=[]
    for j in range(0,rows+1):
        for i in range(-cols-1,cols+1):
            a=(i,j); b=(i+1,j); E.add((a,b))
            if j<rows:
                o=j%2; up1=(i+o,j+1) if o==0 else (i+1,j+1); 
                if o==0: E.add(((i,j),(i-1,j+1))); E.add(((i,j),(i,j+1))); T.append(((i,j),(i+1,j),(i,j+1))); T.append(((i,j),(i,j+1),(i-1,j+1)))
                else: E.add(((i,j),(i,j+1))); E.add(((i,j),(i+1,j+1))); T.append(((i,j),(i+1,j),(i+1,j+1))); T.append(((i,j),(i+1,j+1),(i,j+1)))
    # iをずらして中央の三角を x=0 に
    off=V((-S/2,0,0))
    for a,b in E: beam('fr',vert(*a)+off,vert(*b)+off,bw,bd,NRM,fr,bev=.35)
    hub=[]
    for j in range(rows+1):
        for i in range(-cols-1,cols+2): cyl('hub',2.7,4.4,vert(i,j)+off,fr,rot=NRM.to_track_quat('Z','Y').to_euler(),n=6,smooth=False)
    for t in T:
        A,B,C=[vert(*k)+off for k in t]
        if glass: mesh('gl',[A+NRM*.6,B+NRM*.6,C+NRM*.6],[(0,1,2)],gl)
        if ribs:
            N=5
            for k in range(1,N):
                f=k/N
                for p,q,r in((A,B,C),(B,C,A),(C,A,B)): beam('rib',p.lerp(q,f)+NRM*1.6,p.lerp(r,f)+NRM*1.6,.26,.7,NRM,rb,bev=0)
def hall(y0=0,depth=90,w=170):
    fl=mat('floor','#0C1318',.09,spec=.7,coat=.4); bump(fl,.30,3,.035,.02,rough_var=.05)
    n,l=nodes(fl); br=n.new('ShaderNodeTexBrick'); tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],br.inputs['Vector']); br.inputs['Scale'].default_value=.25; br.inputs['Mortar Size'].default_value=.004; br.offset=0; br.inputs['Color1'].default_value=srgb('#141D23'); br.inputs['Color2'].default_value=srgb('#0F171C'); br.inputs['Mortar'].default_value=srgb('#030506'); l.new(br.outputs['Color'],n['Principled BSDF'].inputs['Base Color'])
    box('floor',(w,depth,.4),(0,y0-depth/2+1.5,-.2),fl); wall=bump(mat('wall','#2A3338',.7),.6,5,.2,.05,col_var=.2)
    box('ceil',(w,depth,1),(0,y0-depth/2-14,46),wall); box('back',(w,1,60),(0,y0-depth-1,20),wall)
    for s in(-1,1): box('side',(1,depth+20,60),(s*w/2,y0-depth/2,20),wall)
    # 窓ぎわの手すり
    met=mat('metal','#9AA6AC',.28,1); gls=mat('rail','#CFEAF0',.03,alpha=.10)
    for i in range(-14,15): box('post',(.07,.07,1.1),(i*3.2,y0-3.4,.55),met)
    tube('hand',[(-46,y0-3.4,1.12),(46,y0-3.4,1.12)],.045,met); box('gr',(92,.03,.85),(0,y0-3.4,.55),gls)
    for x in(-26,-13,13,26): box('bench',(5.4,.7,.42),(x,y0-10.5,.36),mat('bench','#3A2A1E',.45),bev=.08); 
def fishes(n,cx,cy,cz,sp,l,seed=1,m=None):
    r=random.Random(seed); m=m or mat('fish','#06283A',.6); prof=[(-.5,0,.0),(-.3,.06,.10),(0,.07,.13),(.25,.035,.07),(.38,.012,.03)]
    v=[];f=[]
    for x,wy,hz in prof: v+=[(x,wy,0),(x,0,hz),(x,-wy,0),(x,0,-hz)]
    for i in range(4):
        for k in range(4): a=i*4+k; b=i*4+(k+1)%4; f.append((a,b,b+4,a+4))
    k=len(v); v+=[(.36,0,0),(.56,0,.13),(.50,0,0),(.56,0,-.13)]; f.append((k,k+1,k+2,k+3)); me=bpy.data.meshes.new('fish'); me.from_pydata(v,[],f); me.materials.append(m)
    for i in range(n):
        while True:
            a,b,c=[r.uniform(-1,1) for _ in range(3)]
            if a*a+b*b+c*c<1: break
        o=bpy.data.objects.new('fish',me); bpy.context.scene.collection.objects.link(o); q=l*r.uniform(.7,1.3); o.scale=(q,q,q); o.location=(cx+a*sp[0],cy+b*sp[1],cz+c*sp[2]); o.rotation_euler=(0,r.uniform(-.2,.2)+.1,r.uniform(-.3,.3)+math.pi*(seed%2))
