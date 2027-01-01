from human import *
"""部屋の3カット: 1-5b 扉が開く / 2-11 枕元のコップ / 5-2b 皿の上の魚"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 32; h=W*9//16; s=reset()
from mathutils import noise as mn
def nz(x,y,z=0): return mn.noise(V((x,y,z)))
def wood(name,col='#4A3222',sc=1.,ro=.38):
    m=mat(name,col,ro); n,l=nodes(m); b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2*sc,14*sc,14*sc); l.new(tc.outputs['Object'],mp.inputs[0]); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.6; t.inputs['Detail'].default_value=8; t.inputs['Distortion'].default_value=.6; l.new(mp.outputs[0],t.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); c=srgb(col); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=tuple(x*.45 for x in c[:3])+(1,); r.color_ramp.elements[1].position=.7; r.color_ramp.elements[1].color=tuple(x*1.35 for x in c[:3])+(1,); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.002; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def fabric(name,col,ro=.9,sc=700): return bump(mat(name,col,ro),sc,2,.15,.0008)
def pillow(loc,rot,w=.72,d=.46,t=.17,m=None,seed=0):
    def fn(u,v,sg):
        x=(u-.5)*2;y=(v-.5)*2; e=max(0,(1-abs(x)**3.2))**.55*max(0,(1-abs(y)**3.2))**.55; pin=1-.09*(x*x*y*y); z=sg*t/2*e*(1+.18*nz(x*1.6+seed,y*1.6,sg))+.010*nz(x*5+seed,y*5+7)*e; return (x*w/2*pin,y*d/2*pin,z)
    for sg in(1,-1): cloth('pil',lambda u,v:fn(u,v,sg),56,40,m,loc,rot)
def bed(x0,y0,ang=0,L=2.05,B=1.7):
    """x0,y0=枕側の中央。+yへ足"""
    wd=wood('bedw','#3B281C'); wh=fabric('sheet','#D9D6CF'); dv=fabric('duvet','#C9CBCB'); th=fabric('throw','#27485A')
    box('bed',(B+.1,L+.1,.24),(x0,y0+L/2,.17),wd,bev=.02); box('bed',(B,L,.26),(x0,y0+L/2,.42),wh,bev=.06,seg=4); box('bed',(B+.5,.09,1.15),(x0,y0-.07,.57),wood('head','#46301F',.6),bev=.015)
    for i,(px,q) in enumerate(((-.42,.05),(.42,-.06))): pillow((x0+px,y0+.27,.66),(math.radians(24),0,q),m=wh,seed=i*3.1)
    def duv(u,v):
        x=(u-.5)*(B+.62); y=.62+v*(L-.42); ex=max(0,abs(x)-B/2); z=.575+.045*(1-min(1,(max(0,.08-v)/.08)))-0; z-=min(ex*2.6,.36) if ex>0 else 0; xx=x if ex==0 else math.copysign(B/2+min(ex,.05+.10*ex),x); f=.020*nz(x*2.1,y*1.7,1)+.012*nz(x*5.2+3,y*3.1,4)+.007*abs(nz(x*9+y*4,y*2.2,8)); return (x0+xx+(.02*nz(y*3.4,z*2,5) if ex>0 else 0),y0+y,z+f+.02)
    cloth('bed',duv,120,110,dv,thick=.02)
    def thr(u,v):
        x=(u-.5)*(B+.66); y=L-.62+v*.52; ex=max(0,abs(x)-B/2); z=.622-(min(ex*2.6,.40) if ex>0 else 0); xx=x if ex==0 else math.copysign(B/2+.03+min(ex,.05+.10*ex),x); return (x0+xx,y0+y,z+.018*nz(x*2.4+9,y*2.6,1)+.010*nz(x*7,y*6,3)+.012)
    cloth('bed',thr,110,40,th,thick=.012)
def bars(y,w,hh,m,cell=2.6,r=.055,x0=0):
    """三角の格子の窓枠"""
    H_=cell*math.sqrt(3)/2; n=int(w/cell)+3; k=int(hh/H_)+2
    for j in range(k):
        z=j*H_-.25; tube('bar',[(-w/2,y,z),(w/2,y,z)],r,m)
        for i in range(-n,n+1):
            a=x0+(i+(j%2)*.5)*cell
            for q in(-1,1): tube('bar',[(a,y,z),(a+q*cell/2,y,z+H_)],r,m)
def lamp(x,y,z,name='lamp',e=26,rs=.15,hh=.24,st=.30,shade='#E8D2AE'):
    met=mat('brass','#8A6A3A',.3,1); cyl('lampb',.075,.02,(x,y,z+.01),met); cyl('lampb',.011,st,(x,y,z+st/2),met)
    sh=mat('emi_'+name,shade,.9,emit='#FFB064',es=2.6); sh.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.0; lathe('lampb',[(rs*.72,z+st+hh),(rs,z+st)],sh,64,(x,y,0)); L=light('POINT',name,(x,y,z+st+hh*.42),e,'#FFAE62',.035); return L
if K=='1-5b':
    # カメラは戸口(y=-5.4)から窓(y=2.6)を見る
    fl=wood('floorw','#2E2118',.5,.28); box('floor',(9,9,.1),(0,-1.4,-.05),fl); wl=bump(mat('wall','#59544C',.85),14,5,.1,.004); 
    for x in(-3.6,3.6): box('wall',(.1,9,3.2),(x,-1.4,1.6),wl)
    box('ceil',(7.4,9,.1),(0,-1.4,2.95),wl); box('wall',(7.4,.1,.22),(0,2.62,.02),wl); fr=bump(mat('bar','#8C979B',.45),8,4,.1,.004); bars(2.6,7.4,2.9,fr,2.35,.05,.35)
    rug=fabric('rug','#5A4B43',.95,260); box('rug',(3.6,2.6,.02),(.3,.5,.012),rug,bev=.005)
    bed(-2.35,-.6,B=1.55); R=bpy.data.objects
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(('bed','pil')): o.matrix_world=Matrix.Translation((-3.45,.35,0))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation((2.35,.6,0))@o.matrix_world
    nt=wood('nt','#3B281C'); box('nt',(.46,.46,.46),(-3.2,-.92,.23),nt,bev=.012); lamp(-3.2,-.92,.46,'lamp',7)
    m=fabric('chair','#7A5A3A',.9); c=(1.75,.95); box('chair',(.74,.72,.20),(c[0],c[1],.36),m,(0,0,.5),.07,3); box('chair',(.74,.20,.62),(c[0]+.17,c[1]-.31,.62),m,(math.radians(-14),0,.5),.08,3)
    for a in(-.38,.38): box('chair',(.12,.66,.36),(c[0]+a*math.cos(.5),c[1]+a*math.sin(.5),.46),m,(0,0,.5),.05,3)
    cyl('tab',.27,.025,(2.75,.45,.50),wood('tb','#4A3222')); cyl('tab',.02,.48,(2.75,.45,.25),mat('blk','#0A0B0C',.4,1)); cyl('tab',.16,.015,(2.75,.45,.01),mat('blk','#0A0B0C',.4,1))
    def cur(u,v,sx):
        x=sx*(3.45-u*.62); y=2.42+.055*math.sin(u*34)+.012*nz(u*9,v*2); return (x+.01*nz(v*3,u*7),y,2.9*v+.02)
    for sx in(-1,1): cloth('cur',lambda u,v:cur(u,v,sx),150,8,fabric('cur','#4C5A60',.95,300),thick=.004)
    w=s.world.node_tree; from g_window import world; world('#2C8EC2','#0C4C80','#04234A','#01060F',st=.9,rays=.15)
    light('AREA','sea',(0,3.4,2.0),75,'#3E9BD0',6.5,rot=(math.radians(-90-14),0,0),size_y=3); 
    light('AREA','hall',(0,-6.2,2.3),16,'#FFC98E',.8,target=(0,-2,.4))
    camera((.55,-5.3,1.50),(-.25,2.6,1.12),25); camjson('s15')
    rlay('s15_sea',W,h,spp,lights=['sea'],aux=True); rlay('s15_lamp',W,h,spp,lights=['lamp'],world=0); rlay('s15_hall',W,h,spp,lights=['hall'],world=0)
if K=='2-11':
    tb=wood('tb','#3E2A1C',1.4,.30); box('table',(.62,.46,.03),(0,0,-.015),tb,bev=.006); g=glassm('glass'); wa=glassm('water','#F2FBFF',1.333)
    r=.034;H_=.118; lathe('glass',[(0,.0),(r*.86,0),(r*.90,.002),(r,H_),(r-.0006,H_+.0009),(r-.0018,H_),(r*.90-.0020,.011),(r*.6,.0085),(0,.008)],g,128,(0,0,0)); wl=.074; rr=lambda z:(r*.90-.0020)+(r-.0018-(r*.90-.0020))*(z-.011)/(H_-.011)
    lathe('water',[(0,.0078),(r*.6,.0083),(rr(.011)+.0001,.0108),(rr(wl)+.0001,wl+.0011),(rr(wl)-.0012,wl+.0003),(rr(wl)-.004,wl),(0,wl)],wa,128)
    L=lamp(.225,.115,0,'lamp',4.2,.085,.14,.17); bk=mat('book','#24435A',.55); box('book',(.15,.21,.024),(-.175,.055,.012),bk,(0,0,.35),.002); box('book',(.146,.206,.018),(-.176,.055,.012),mat('page','#D8D0BE',.9),(0,0,.35)); box('key',(.054,.086,.0012),(-.165,.055,.0252),mat('card','#C9CED1',.3),(0,0,.12),.0005)
    # 奥: 白い布の寝台と、窓の青
    wh=fabric('sheet','#CFCBC3'); cloth('bed',lambda u,v:((u-.5)*3.2+.2,.55+v*1.7,-.02+.10*math.sin(min(1,v*4)*1.57)+.03*nz(u*6,v*5)+.016*nz(u*15,v*9,3)),140,90,wh); pillow((-.55,.98,.13),(math.radians(16),0,.15),m=wh)
    bars(3.6,8,4,mat('bar','#7F8C92',.5),1.9,.045,.4); 
    from g_window import world; world('#2C8EC2','#0C4C80','#04234A','#01060F',st=.8,rays=.1); light('AREA','sea',(-1.2,3.3,1.7),46,'#3E9BD0',4,target=(0,0,0)); wl_=mat('wall','#4A453E',.9); box('wall',(8,.1,1.2),(0,3.7,-.9),wl_); box('wall',(.1,6,4),(2.6,1,1),wl_)
    camera((-.02,-.62,.158),(.018,0,.072),70,fstop=3.2,focus=.615); camjson('s211')
    rlay('s211_lamp',W,h,spp*2,lights=['lamp'],world=0,aux=True); rlay('s211_sea',W,h,spp*2,lights=['sea'])
