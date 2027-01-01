"""3本を束ねた直径3mの柱と、両手を広げた人"""
from base import *
W,sp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; s=start(); world('#4A6A98',.30); R=random.Random(3)
def wood(name,c1,c2,end=False):
    m=mat(name,c2,.75); n,l=nodes(m); b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); hs=None; col=None
    mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,1) if end else (7,7,.45); l.new(tc.outputs['Object'],mp.inputs[0])
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.4; t.inputs['Detail'].default_value=10; t.inputs['Roughness'].default_value=.68; t.inputs['Distortion'].default_value=.6; l.new(mp.outputs[0],t.inputs['Vector'])
    t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=.9; t2.inputs['Detail'].default_value=5; l.new(tc.outputs['Object'],t2.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[1].position=.66; e[0].color=srgb(c1); e[1].color=srgb(c2); l.new(t.outputs[0],r.inputs[0]); hv=n.new('ShaderNodeHueSaturation'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.55; mr.inputs['To Max'].default_value=1.35; l.new(t2.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],hv.inputs['Value']); l.new(r.outputs[0],hv.inputs['Color']); l.new(hv.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.05; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
ws=[wood(f'w{i}',a,b) for i,(a,b) in enumerate((('#2E1A10','#A06C42'),('#331E13','#B07A4C'),('#2A180F','#946038')))]
from mathutils import noise as mn
PX=1.55
for k in range(3):
    a=math.radians(-90+60+120*k); cx,cy=PX+.785*math.cos(a),.785*math.sin(a); n=140; q=90; v=[];f=[]
    for j in range(q+1):
        z=-.3+j*9/q
        for i in range(n): t=i/n*math.tau; r_=.685*(1+.018*math.sin(3*t+k)+.012*mn.noise(V((math.cos(t)*7+k*9,math.sin(t)*7,z*.35)))+.010*abs(mn.noise(V((math.cos(t)*26,math.sin(t)*26+k*5,z*.25))))); v.append((r_*math.cos(t),r_*math.sin(t),z))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(q) for i in range(n)]; mesh('log',v,f,ws[k],loc=(cx,cy,0),smooth=True)
# 鉄の輪: 3本の外側に沿う帯
ir=bump(mat('iron','#2A2624',.5,.75),6,8,.5,.012,col_var=.3,rough_var=.15); C=[(PX+.785*math.cos(math.radians(-30+120*k)),.785*math.sin(math.radians(-30+120*k))) for k in range(3)]; hull=[]
for k in range(3):
    a0=math.radians(-30+120*k)
    for t in np.linspace(-math.pi/3,math.pi/3,30): hull.append((C[k][0]+.715*math.cos(a0+t),C[k][1]+.715*math.sin(a0+t)))
for z in(3.0,6.1):
    v=[];f=[]; n=len(hull)
    for x,y in hull: ox,oy=x-PX,y; L=math.hypot(ox,oy); u=(1+.045/L); v+=[(x,y,z-.17),(PX+ox*u,oy*u,z-.17),(PX+ox*u,oy*u,z+.17),(x,y,z+.17)]
    f=[(4*i+a,4*((i+1)%n)+a,4*((i+1)%n)+(a+1)%4,4*i+(a+1)%4) for i in range(n) for a in range(4)]; mesh('iron',v,f,ir)
    for i in range(0,n,6): x,y=hull[i]; bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.045,location=(PX+(x-PX)*1.03,y*1.03,z)); bpy.context.object.data.materials.append(ir)
# 地面と石
gd=bump(mat('gd','#4A3A2A',.95),3,12,.9,.05,col_var=.4); n=120; mesh('gd',[(-12+24*i/n,-9+22*j/n,.10*mn.noise(V((i*.12,j*.12,0)))+.03*mn.noise(V((i*.7,j*.7,3)))) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],gd,smooth=True)
sm_=[bump(mat(f'st{i}',c,.85),4,8,.4,.03,col_var=.3) for i,c in enumerate(('#8A8074','#6F675E','#A0937F'))]
for i in range(420):
    a=R.uniform(0,6.28); d=1.75+abs(R.gauss(0,.75)); x,y=PX+d*math.cos(a),d*math.sin(a); r_=R.uniform(.07,.24)
    if y<-1.9 and abs(x-PX+.1)<.9: continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1,location=(x,y,r_*.35)); o=bpy.context.object; sd=R.random()*99
    for q in o.data.vertices: q.co*=1+.22*mn.noise(q.co*1.3+V((sd,0,0)))
    o.scale=(r_*R.uniform(.8,1.4),r_*R.uniform(.8,1.3),r_*R.uniform(.55,.9)); o.rotation_euler=(0,0,sd); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.materials.append(sm_[i%3])
# 両手を広げた人(1.7m)
human((PX-.02,-2.05,0),1.70,0,'man','#E8E4DA','#2A3444',seed=4,pose=dict(sh=(.101,-.004,.785),el=(.255,.0,.790),wr=(.385,.004,.795),sh2=(-.101,-.004,.785),el2=(-.255,.0,.790),wr2=(-.385,.004,.795)))
light('AREA','key',(-5,-7,7),900,'#FFC48A',2.2,target=(PX,0,2.6)); light('AREA','rim',(6.5,2.5,6.5),1300,'#7FB0FF',2.5,target=(PX,0,3)); light('AREA','rim2',(-4.5,3.5,5),500,'#6FA0F0',2,target=(PX,0,3)); light('AREA','low',(1,-6,.6),50,'#FFB070',2,target=(PX,0,1.5))
camera((-.55,-9.6,1.15),(-.55,0,2.42),33); png(out,W,sp,.1,'AgX - Medium High Contrast')
