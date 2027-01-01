from base import *
W,sp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; s=start()
# 空(海への映り込み用)
n,l=s.world.node_tree.nodes,s.world.node_tree.links; tc=n.new('ShaderNodeTexCoord'); se=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],se.inputs[0]); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=srgb('#BFE6FF'); e[1].position=.55; e[1].color=srgb('#061236'); q=e.new(.12); q.color=srgb('#2E78C8'); l.new(se.outputs['Z'],r.inputs[0]); l.new(r.outputs[0],n['Background'].inputs[0]); n['Background'].inputs[1].default_value=.8
# 単位は100m
sea=mat('sea','#021A36',.12,spec=.6); N,L=nodes(sea); g=N.new('ShaderNodeNewGeometry'); hs=[]
for sc,d in((.35,4),(1.7,6)):
    t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=d; L.new(g.outputs['Position'],t.inputs['Vector']); hs.append(t.outputs[0])
ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35; L.new(hs[1],ad.inputs[0]); L.new(hs[0],ad.inputs[2]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.6; L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal'])
mesh('sea',[(-9000,-300,0),(9000,-300,0),(9000,16000,0),(-9000,16000,0)],[(0,1,2,3)],sea)
co=bump(mat('conc','#C9D2D8',.55),4,6,.2,.02,col_var=.2); dk=mat('dk','#3A4650',.4,.5); em=mat('em','#000000',emit='#8FE6FF',es=9); wm=mat('wm','#000000',emit='#FFD27A',es=7)
# 海の港
lathe('port',[(0,.42),(.35,.42),(.5,.32),(1.3,.30),(1.45,.2),(2.0,.2),(2.05,.08),(2.05,-.2)],co,128); lathe('p2',[(2.25,.12),(2.45,.12),(2.5,-.1),(2.2,-.1),(2.25,.12)],dk,128)
for i in range(6): a=i*math.tau/6; beam('b',(1.9*math.cos(a),1.9*math.sin(a),.12),(2.35*math.cos(a),2.35*math.sin(a),.1),.18,.05,(0,0,1),co,bev=.01)
for r_,k in((1.42,60),(2.02,90)):
    for i in range(k): a=i*math.tau/k; box('w',(.035,.035,.035),(r_*math.cos(a),r_*math.sin(a),.24 if r_<2 else .15),wm)
cyl('tw',.22,.9,(0,0,.8),co,r2=.07); cyl('c',.05,400,(0,0,200),em)
# スカイツリー(高さ634m、同じ縮尺)
X=-7.5; st=mat('st','#E6EEF4',.35,.0,emit='#E8F6FF',es=1.6); T=mat('t2','#DDE8F0',.3,emit='#CFEAFF',es=1.8)
def rad(z): return .34*(1-z/3.5)**1.0*.55+.15 if z<3.5 else .15
for k in range(12):
    a=k*math.tau/12; pts=[(X+rad(z)*math.cos(a+z*.0),rad(z)*math.sin(a),z) for z in np.linspace(0,4.7,30)]; tube('st',pts,.03,st,8)
for z in np.arange(.15,4.7,.16):
    r_=rad(z); tube('st',[(X+r_*math.cos(a),r_*math.sin(a),z+(.08 if i%2 else 0)) for i,a in enumerate(np.linspace(0,math.tau,25)[:-1])],.012,st,6,closed=True)
cyl('core',.09,4.8,(X,0,2.4),st)
lathe('d1',[(.15,3.32),(.36,3.5),(.36,3.62),(.15,3.68)],T,48,loc=(X,0,0)); lathe('d2',[(.12,4.38),(.24,4.5),(.24,4.6),(.12,4.66)],T,48,loc=(X,0,0)); cyl('an',.075,1.5,(X,0,5.5),st,r2=.03); cyl('isl',.75,.16,(X,0,.03),co); 
light('SUN','sun',(0,0,0),3.4,'#FFF0D8',.02,rot=(math.radians(58),0,math.radians(-48))); light('POINT','g',(0,-1,3),900,'#8FE6FF',.5)
camera((-8.,-78.,4.6),(-8.,0,4.6),32); s.camera.data.shift_x=-.0; s.camera.data.shift_y=.185
png(out,W,sp,-.35)
