from base import *
W,sp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; s=start(); R=random.Random(5); world('#1A2030',.25)
# 撚った糸の束。x方向にのび、BXで切れる
BX=1.1
def hot(name,col,ro,me):
    m=mat(name,col,ro,me); n,l=nodes(m); g=n.new('ShaderNodeNewGeometry'); se=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],se.inputs[0]); a=n.new('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[1].default_value=BX; l.new(se.outputs[0],a.inputs[0]); b=n.new('ShaderNodeMath'); b.operation='ABSOLUTE'; l.new(a.outputs[0],b.inputs[0])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=srgb('#FF9A20'); e[1].position=.95; e[1].color=(0,0,0,1)
    for p,c in((.22,'#FF3A08'),(.45,'#C00A04'),(.70,'#4A0402')): x=e.new(p); x.color=srgb(c)
    mr=n.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=2.3; l.new(b.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],r.inputs[0]); q=n['Principled BSDF']; l.new(r.outputs[0],q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value=1.15; return m
M=[hot('k1','#AEB6BE',.28,.85),hot('k2','#6E767E',.32,.85),hot('k3','#D8DEE4',.25,.8)]
K=[]
for ring,(rr,k) in enumerate(((0,1),(.17,6),(.34,12),(.51,18),(.66,26))):
    for i in range(k): K.append((rr,i*math.tau/k+ring*.3))
def base(x,rr,a0): a=a0+x*1.05; return V((x,rr*math.cos(a),rr*math.sin(a)))
keep=set(R.sample(range(len(K)),4))
for j,(rr,a0) in enumerate(K):
    for sd in(-1,1):
        end=BX+sd*R.uniform(.28,1.15); L=R.uniform(1.1,2.3); fl=R.uniform(.25,1.25); cur=R.uniform(-1.5,1.5); pts=[]
        for x in np.linspace(sd*16,end,130):
            x=float(x); p=base(x,rr,a0); d=(x-end)*sd; t=max(0,1-d/L); 
            if t>0:
                a=a0+x*1.05; o=V((0,math.cos(a+cur*t),math.sin(a+cur*t))); p=p+o*fl*t**2.3+V((0,0,1))*.12*math.sin(t*5+j)*t**2
            pts.append(p)
        o=tube('k',pts,.082,M[j%3],10); P_=o.data.splines[0].points
        for q_,p_ in zip(P_,np.linspace(sd*16,end,130)): q_.radius=.42+.58*min(1,max(0,((p_-end)*sd)/1.3))
# まだつながっている、張りつめた数本
for j in range(5):
    a=R.uniform(0,6.28); tube('th',[base(x,.30,a)*1 if abs(x-BX)>1.6 else V((x,.30*math.cos(a+x*1.05)*(.35+.4*abs(x-BX)),.30*math.sin(a+x*1.05)*(.35+.4*abs(x-BX)))) for x in np.linspace(BX-3,BX+3,60)],.028,M[0],8)
# 飛び散る切れはし
em=mat('sp','#000000',emit='#FF8A30',es=14)
for i in range(150):
    d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); r_=abs(R.gauss(0,1.5))+.3; p=V((BX,0,0))+d*r_; q=p+d*R.uniform(.03,.22); tube('sp',[p,q],R.uniform(.006,.018),em,6)
# 昇降機
wh=bump(mat('wh','#E9EDF0',.35),3,4,.08,.01); dk=mat('dk','#20262C',.4,.6); wi=mat('wi','#000000',emit='#FFB040',es=1.6); bl=mat('bl','#2E78C8',.4)
C=-5.3; q=(0,math.pi/2,0)
lathe_=lambda pr,m:lathe('cl',pr,m,64)
o=lathe_([(.78,-1.25),(1.05,-1.1),(1.18,-.8),(1.18,.8),(1.05,1.1),(.78,1.25)],wh); o.rotation_euler=q; o.location=(C,0,0)
for z in(-.95,.95): o=cyl('bnd',1.2,.12,(C+z,0,0),dk,q,64)
o=cyl('bnd',1.195,.10,(C+.62,0,0),bl,q,64)
for i in range(16): a=i*math.tau/16; box('w',(.62,.26,.06),(C-.08,1.17*math.cos(a),1.17*math.sin(a)),wi,rot=(a+math.pi/2+math.pi,0,0),bev=.02)
for z in(-1.55,1.55):
    for a in(.3,2.4,4.5): cyl('ro',.26,.3,(C+z,.88*math.cos(a),.88*math.sin(a)),dk,(a,0,0),32)
    cyl('fr',.9,.14,(C+z,0,0),dk,q,48)
light('AREA','key',(1,-9,9),1500,'#DDE8FF',4,target=(-2,0,0)); light('AREA','rim',(3,8,7),3200,'#9FC4FF',4,target=(0,0,0)); light('AREA','low',(-8,-6,-7),500,'#6F8FC0',5,target=(-3,0,0)); light('POINT','fire',(BX,-1.4,0),420,'#FF5A20',.5)
camera((-.5,-19.,-.25),(-.5,0,-.25),42,roll=0); c=s.camera; c.rotation_euler=(V((0,1,0)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(math.radians(-31),3,'Z')).to_euler()
png(out,W,sp,0,'AgX - Medium High Contrast')
