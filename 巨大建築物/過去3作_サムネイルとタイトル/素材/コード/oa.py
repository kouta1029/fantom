from base import *
from mathutils import noise as mn
W,sp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; s=start(); world('#A8C8E8',.55)
# 単位km。海面z=0、海底-3.5。富士山3.776km、球の直径0.5km、らせんの直径0.6km
FX=-.05
def hgt(x,y):
    r=math.hypot(x,y); a=math.atan2(y,x); h=3.776*math.exp(-(r/3.75)**1.02) if r>.33 else 0; top=3.776*math.exp(-(.33/3.75)**1.02)
    if r<=.33: h=top-.10*(1-(r/.33)**2)**.6
    g=mn.noise(V((math.cos(a)*5.5,math.sin(a)*5.5,r*.35)))+.6*mn.noise(V((math.cos(a)*14,math.sin(a)*14,r*.6+4))); amp=.13*min(1,max(0,(r-.28)/1.3)); rg=mn.noise(V((x*3,y*3,1)))*.05+mn.noise(V((x*9,y*9,2)))*.022
    return h*(3.776/top)*1.0 -.0+(-abs(g)*amp+amp*.3)+rg*min(1,max(0.25,r/2))
nx,ny=520,380; xs=np.linspace(-6,6,nx); ys=-np.linspace(0,1,ny)**1.6*26+1.2; v=[(x+FX,y,hgt(x,y)-3.5) for y in ys for x in xs]; f=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(ny-1) for i in range(nx-1)]
m=mat('fuji','#4A4744',.9); n,l=nodes(m); g=n.new('ShaderNodeNewGeometry'); se=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],se.inputs[0]); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=3.2; t.inputs['Detail'].default_value=10; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.8,1.8,.35); l.new(g.outputs['Position'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs['Vector'])
a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=2.6; l.new(t.outputs[0],a.inputs[0]); l.new(se.outputs['Z'],a.inputs[2]); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.42; mr.inputs['From Max'].default_value=.62; l.new(a.outputs[0],mr.inputs['Value']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value=srgb('#4C4F5A'); mx.inputs['B'].default_value=srgb('#FFFFFF'); l.new(mr.outputs[0],mx.inputs['Factor']); l.new(mx.outputs['Result'],n['Principled BSDF'].inputs['Base Color'])
t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=22; t2.inputs['Detail'].default_value=8; l.new(g.outputs['Position'],t2.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.03; l.new(t2.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],n['Principled BSDF'].inputs['Normal'])
mesh('fuji',v,f,m,smooth=True)
if len(sys.argv)<5:
    pass
else:   # 街とらせんだけの層
    bpy.data.objects['fuji'].is_holdout=False; bpy.data.objects['fuji'].hide_render=True
    SX,SY=2.72,-6.; gl=mat('gl','#000000',emit='#FF9E2A',es=1.5); fr=mat('fr','#BFEFFF',.3,emit='#4FC8FF',es=.3); wn=mat('wn','#000000',emit='#FFB040',es=.75); dk=mat('dk','#20323E',.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=.25,location=(SX,SY,-.262)); o=bpy.context.object; o.data.materials.append(fr); w=o.modifiers.new('w','WIREFRAME'); w.thickness=.006; w.use_replace=True
    R=random.Random(3)
    for lv in(-.14,-.05,.05,.13):
        rr=math.sqrt(.23**2-lv**2); cyl('d',rr,.008,(SX,SY,-.262+lv),dk)
        for i in range(70): q=rr*math.sqrt(R.random())*.9; an=R.random()*6.28; h=R.uniform(.015,.05); box('b',(.013,.013,h),(SX+q*math.cos(an),SY+q*math.sin(an),-.262+lv+h/2),wn)
    box('t',(.05,.05,.42),(SX,SY,-.262),wn)
    P=[(SX+.30*math.cos(q),SY+.30*math.sin(q),-.50-3.0*q/(7.5*math.tau)) for q in np.linspace(0,7.5*math.tau,600)]; tube('sp',P,.026,gl,10); lathe('st',[(0,.12),(.16,.12),(.26,.0),(.34,-.02),(.34,-.06)],gl,48,loc=(SX,SY,-3.46))
light('SUN','sun',(0,0,0),5.2,'#FFD9B0',.03).rotation_euler=V((-.75,-.42,.62)).to_track_quat('Z','Y').to_euler()
c=camera((0,-60,-1.50),(0,0,-1.50),50); c.data.type='ORTHO'; c.data.ortho_scale=4.75*16/9
png(out,W,sp,0)
