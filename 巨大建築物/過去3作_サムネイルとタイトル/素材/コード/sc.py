from base import *
W,sp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; s=start(); world('#000000',0); R=random.Random(2)
wl=bump(mat('wall','#8A6A4C',.55,.1),1.5,6,.12,.01,col_var=.12); mt=bump(mat('mt','#C9B8A4',.28,.85),20,4,.05,.002); dk=mat('dk','#1C1714',.5,.4)
wx,wz,wr=1.15,2.0,1.72    # 窓の中心と半径
# 壁(丸い穴)
n=128; v=[];f=[]
for i in range(n):
    a=i/n*math.tau; c_,s_=math.cos(a),math.sin(a); k=9/max(abs(c_),abs(s_)); 
    v+=[(wx+wr*1.03*c_,0,wz+wr*1.03*s_),(wx+k*c_,0,wz+k*s_),(wx+wr*1.03*c_,.5,wz+wr*1.03*s_)]
for i in range(n): j=(i+1)%n; f+=[(3*i,3*i+1,3*j+1,3*j),(3*i,3*j,3*j+2,3*i+2)]
mesh('wall',v,f,wl)
def ring(r0,r1,y0,y1,m): o=lathe('ring',[(r0,y0),(r1,y0),(r1,y1),(r0,y1)],m,160,closed=True); o.rotation_euler=(math.pi/2,0,0); o.location=(wx,0,wz)
ring(wr*.97,wr*1.13,-.1,.09,mt); ring(wr*.955,wr*.99,-.45,.02,dk); ring(wr*1.17,wr*1.19,-.02,.03,dk)
for i in range(28): a=(i+.5)*math.tau/28; cyl('bo',.032,.03,(wx+wr*1.05*math.cos(a),-.10,wz+wr*1.05*math.sin(a)),dk,(math.pi/2,0,0),6,smooth=False)
for x in(-3.6,-1.55,3.75,5.6): box('seam',(.025,.02,12),(x,-.005,2),dk)
for z in(.35,3.95): box('seam',(20,.02,.02),(0,-.005,z),dk)
box('floor',(20,8,.1),(0,-4,-.05),bump(mat('fl','#4A3626',.4),3,5,.1,.01)); rail=mat('rail','#D8C4A8',.25,.9)
tube('rail',[(-6,-.42,.98),(8,-.42,.98)],.03,rail,16); [tube('rail',[(x,-.42,0),(x,-.42,.98)],.02,rail,12) for x in(-3,-.9,3.1,5)]
# 人の後ろ姿
human((wx-.80,-1.0,0),1.66,.12,'man','#2A3038','#15181C',seed=4)
# 地球とケーブル
D=60.; E_=V((wx+.42,0,wz+.2))-V((.25,-6.4,1.75)); E_=E_.normalized()*D+V((.25,-6.4,1.75))
earth(9.6,E_,(math.radians(8),math.radians(-10),math.radians(112)))
m_=bpy.data.materials['earth'].node_tree.nodes['Principled BSDF']; m_.inputs['Specular IOR Level'].default_value=0.
cab=mat('cab','#000000',emit='#CFF4FF',es=5); a=E_+V((-1.,-9.75,-.6)); b=V((wx+.62,1.6,wz+3.2)); v=[];f=[]
tube('cab',[b+(a-b)*t for t in np.linspace(0,1,40)],.017,cab,8)
sg=light('SUN','sun',(0,0,0),5.,'#FFFFFF',.01,rot=None,target=None); sg.rotation_euler=V((-.75,-.62,.55)).to_track_quat('Z','Y').to_euler()
for o in list(bpy.data.objects):   # 太陽は外だけ
    pass
ec=bpy.data.collections.new('外'); 
for o in bpy.data.objects:
    if o.name.split('.')[0] in('earth','cloud'): ec.objects.link(o)
sg.light_linking.receiver_collection=ec
light('AREA','warm',(-3.2,-3.2,4.6),150,'#FF8A3C',1.6,target=(-1.6,0,1.6)); light('AREA','warm2',(4.8,-2.6,.6),45,'#FF7A30',1.2,target=(3.6,0,2)); light('AREA','top',(wx,-2.6,5.2),50,'#FFB070',1.,target=(wx,-.6,1)); light('AREA','blue',(wx+.4,.9,wz+.3),170,'#8CC4FF',2.2,target=(wx-.3,-3,1.0))
camera((.25,-6.4,1.75),(.25,0,2.02),40)
png(out,W,sp,.1,'AgX - Medium High Contrast')
