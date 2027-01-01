from human import *
"""6-9b: 海の底で、コンクリートの梁を押し曲げる装置"""
W=int(sys.argv[1]) if len(sys.argv)>1 else 640; spp=int(sys.argv[2]) if len(sys.argv)>2 else 24; h=W*9//16; s=reset(); s.world.node_tree.nodes['Background'].inputs[1].default_value=0; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.75,1,1)
K=10.  # 10倍の大きさで作る(cm→dm)
co=bump(mat('conc','#7A746A',.90),3.2,14,.75,.020,col_var=.34); n,l=nodes(co); st=bump(mat('steel','#9AA2A6',.26,.95),14,8,.14,.002,rough_var=.14); yl=bump(mat('yel','#B07A18',.42),9,8,.25,.004,col_var=.25,rough_var=.16); dk=bump(mat('dark','#22282B',.5,.4),10,6,.2,.004,rough_var=.12); md=bump(mat('mud','#6E675A',.95),3,10,.9,.06,col_var=.3); rb=mat('rubber','#0E1011',.6)
# 梁 40×40×200mm → 4×4×20(単位=1cm)。x方向に長い
b=box('beam',(20,4,4),(0,0,0),co,bev=.10,seg=3); sub=b.modifiers.new('s','SUBSURF'); sub.subdivision_type='SIMPLE'; sub.levels=sub.render_levels=5; tx=bpy.data.textures.new('n','CLOUDS'); tx.noise_scale=.55; dm=b.modifiers.new('d','DISPLACE'); dm.texture=tx; dm.strength=.10; dm.mid_level=.5
R=random.Random(3)
# 気泡の穴
pit=mat('pit','#57534A',1.)
for _ in range(64): x,z=R.uniform(-9.4,9.4),R.uniform(-1.85,1.85); r=.018+.055*R.random()**2.6; cyl('beam',r,.012,(x,-2.032,z),pit,(math.pi/2,0,0),12)
# 下の支え2つ
for x in(-7.5,7.5): cyl('rig',.75,5.2,(x,0,-2.78),st,(math.pi/2,0,0),48); box('rig',(2.6,5.6,2.6),(x,0,-4.55),yl,bev=.12,seg=3); [cyl('rig',.24,.2,(x+u,-2.86,-4.6+v),st,(math.pi/2,0,0),6,smooth=False) for u in(-.85,.85) for v in(-.7,.7)]
box('rig',(26,6.4,1.5),(0,0,-6.6),yl,bev=.12,seg=3); [box('rig',(1.9,1.9,24),(x,y,5.0),yl,bev=.12,seg=3) for x in(-11.6,11.6) for y in(2.4,)]; box('rig',(26,3.2,2.6),(0,2.4,13.8),yl,bev=.12,seg=3)
for x in np.linspace(-10,10,9): cyl('rig',.22,.24,(x,-3.28,-6.6),st,(math.pi/2,0,0),6,smooth=False)
# 押す棒
cyl('rod',.62,9.,(0,0,7.3),st,(0,0,0),64); cyl('rod',.95,.9,(0,0,3.35),st,(0,0,0),64); cyl('rod',.70,5.0,(0,0,2.68),st,(math.pi/2,0,0),48); box('rod',(1.7,4.6,.7),(0,0,3.05),st,bev=.08)
lathe('rig',[(.66,8.6),(1.5,8.6),(1.65,8.8),(1.65,13.),(1.5,13.1)],dk,64); lathe('rig',[(1.8,9.4),(1.8,9.9),(1.62,9.9)],st,64); lathe('rig',[(1.62,9.4),(1.8,9.4)],st,64)
# 油圧の管とケーブル
tube('rig',spl([(1.5,-.4,12.2),(3.5,-1.4,12.4),(6.2,-1.0,9.8),(9.4,.6,6.4),(11.2,1.2,1.5),(12.6,.6,-5.5)],14),.26,rb,12); tube('rig',spl([(-1.5,-.3,11.2),(-4.,-1.0,10.8),(-7.5,.2,7.8),(-10.3,1.2,3.0),(-12.4,1.,-4.)],14),.17,rb,12)
# ひずみを測る線
tube('beam_wire',spl([(4.2,-2.10,.9),(4.6,-2.3,.2),(5.4,-2.8,-2.2),(6.0,-3.3,-5.),(8.5,-4.,-6.8)],12),.055,mat('w','#B8322A',.5),8)
# 泥
from mathutils import noise as mn
nn=170; v=[];f=[]
for j in range(nn+1):
    for i in range(nn+1): x=-90+180*i/nn; y=-22+190*(j/nn)**1.7; v.append((x,y,-8.0+1.1*mn.noise(V((x*.06,y*.06,1)))+.35*mn.noise(V((x*.3,y*.3,4)))-.004*max(0,y-20)))
f=[(j*(nn+1)+i,j*(nn+1)+i+1,(j+1)*(nn+1)+i+1,(j+1)*(nn+1)+i) for j in range(nn) for i in range(nn)]; mesh('bg',v,f,md,smooth=True)
# 奥でぼける、潜水船のうで
q=[(26,34,20),(20,30,14),(14,27,9.5)]; [cyl('bg',1.7,(V(a)-V(c)).length+1.2,tuple((V(a)+V(c))/2),yl,(V(a)-V(c)).to_track_quat('Z','Y').to_euler(),32) for a,c in zip(q[:-1],q[1:])]; [cyl('bg',2.3,3.6,p,dk,(math.pi/2,0,0),32) for p in q[:2]]; [box('bg',(4.6,.9,1.),(12.6,27,8.8+d),st,rot=(0,.5+d*.12,0),bev=.1) for d in(-1.3,1.3)]
light('SPOT','key',(-44,-15,27),3.0e5,'#EAF4FF',1.1,target=(0,2,-1),spot=44,blend=.6); light('SPOT','key',(30,48,30),3.4e5,'#DDEEFF',1.6,target=(2,2,2),spot=40,blend=.6); light('SPOT','key',(16,-40,34),3.4e4,'#EAF4FF',1.6,target=(-2,0,0),spot=34,blend=.7); light('AREA','low',(8,-26,-5),5200,'#CFE8F4',14,target=(0,0,-1))
camera((-2.6,-30.5,-3.4),(.15,0,.55),46,fstop=.16,focus=28.6); camjson('rig')
for tag,hide,hold in(('bg',['beam','rod','rig'],[]),('rig',['beam','rod'],['bg']),('beam',['bg','rig'],[]),('rod',['beam','bg','rig'],[])):
    # 隠した物の影や照り返しは残す
    keep=[o for o in s.objects if any(o.name.startswith(k) for k in hide)]; [setattr(o,'visible_camera',False) for o in keep]; rlay(f'rig_{tag}_key',W,h,spp,lights=['key'],holdout=hold,aux=tag!='bg'); rlay(f'rig_{tag}_low',W,h,max(12,spp//2),lights=['low'],holdout=hold); [setattr(o,'visible_camera',True) for o in keep]
