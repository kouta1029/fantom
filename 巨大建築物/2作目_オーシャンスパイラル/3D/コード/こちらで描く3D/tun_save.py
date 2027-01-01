from human import *
from PIL import Image,ImageDraw,ImageFont
"""らせんの管の中で、列車とすれ違う(4-3a)。人の車、酸素のタンク、海底の鉱石の順に通る
使い方: tun.py 横幅 サンプル数 最初のコマ 最後のコマ [飛ばし]"""
W=int(sys.argv[1]); spp=int(sys.argv[2]); F0,F1=int(sys.argv[3]),int(sys.argv[4]); ST=int(sys.argv[5]) if len(sys.argv)>5 else 1; h=W*9//16; TAG=f'tun{W}'
OUT=f'/home/claude/bl/lay/{TAG}/'; os.makedirs(OUT,exist_ok=True)
s=reset(); T00=time.time(); s.world.node_tree.nodes['Background'].inputs[1].default_value=0; s.cycles.max_bounces=3; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=2; s.cycles.transparent_max_bounces=5; s.cycles.adaptive_threshold=.06; s.cycles.denoising_quality='BALANCED'; s.cycles.denoising_prefilter='FAST'; s.cycles.sample_clamp_indirect=3; s.render.fps=24
RB=300.;R=8.;DK=-4.6;S0,S1=-14.,176.
cs=lambda q,x,z:V((RB-(RB-x)*math.cos(q/RB),(RB-x)*math.sin(q/RB),z))
def sweep(name,prof,m,ds=2.,closed=True,smooth=False,s0=S0,s1=S1):
    """断面(x,z)を、曲がった管に沿って伸ばす"""
    n=int(round((s1-s0)/ds))+1;k=len(prof); v=[cs(s0+i*ds,x,z) for i in range(n) for x,z in prof]; f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k if closed else k-1)]; return mesh(name,v,f,m,smooth=smooth)
rect=lambda x0,x1,z0,z1:[(x0,z0),(x0,z1),(x1,z1),(x1,z0)]
def path(name,x,z,r,m,n=10,ds=2.,sag=0):
    q=np.arange(S0,S1+.01,ds if not sag else 1.); return tube(name,[tuple(cs(a,x,z-(sag*math.sin(math.pi*((a/8.)%1))))) for a in q],r,m,n)
# ---- 材料 ----
def lining():
    m=mat('lining','#8B8C86',.78); n,l=nodes(m); b=n['Principled BSDF']; uv=n.new('ShaderNodeUVMap'); br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1.; br.inputs['Brick Width'].default_value=4.; br.inputs['Row Height'].default_value=2.6; br.inputs['Mortar Size'].default_value=.022; br.inputs['Mortar Smooth'].default_value=.3; br.inputs['Color1'].default_value=srgb('#7E807A'); br.inputs['Color2'].default_value=srgb('#96968E'); br.inputs['Mortar'].default_value=srgb('#1E1F1D'); l.new(uv.outputs[0],br.inputs['Vector'])
    mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.7,.16,1); l.new(uv.outputs[0],mp.inputs['Vector']); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.62; l.new(mp.outputs[0],t.inputs['Vector']); r=n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.36; r.inputs['From Max'].default_value=.68; r.inputs['To Min'].default_value=1.12; r.inputs['To Max'].default_value=.38; l.new(t.outputs['Fac'],r.inputs['Value'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1.; l.new(br.outputs['Color'],mx.inputs['A']); l.new(r.outputs['Result'],mx.inputs['B']); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    rr=n.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value=.40; rr.inputs['From Max'].default_value=.66; rr.inputs['To Min'].default_value=.80; rr.inputs['To Max'].default_value=.30; l.new(t.outputs['Fac'],rr.inputs['Value']); l.new(rr.outputs['Result'],b.inputs['Roughness'])
    t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=3.; t2.inputs['Detail'].default_value=7; l.new(uv.outputs[0],t2.inputs['Vector']); a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.35; l.new(t2.outputs['Fac'],a.inputs[0]); iv=n.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1.; l.new(br.outputs['Fac'],iv.inputs[1]); l.new(iv.outputs[0],a.inputs[2]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.03; l.new(a.outputs[0],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal']); return m
def wet(name,col,s1=.45,lo=.05,hi=.55):
    """ぬれた床: 水たまりだけ、つやが出る"""
    m=mat(name,col,.5,spec=.6); n,l=nodes(m); b=n['Principled BSDF']; g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s1; t.inputs['Detail'].default_value=6; l.new(g.outputs['Position'],t.inputs['Vector']); r=n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.44; r.inputs['From Max'].default_value=.56; r.inputs['To Min'].default_value=lo; r.inputs['To Max'].default_value=hi; l.new(t.outputs['Fac'],r.inputs['Value']); l.new(r.outputs['Result'],b.inputs['Roughness'])
    c=n.new('ShaderNodeMapRange'); c.inputs['From Min'].default_value=.44; c.inputs['From Max'].default_value=.58; c.inputs['To Min'].default_value=.35; c.inputs['To Max'].default_value=1.1; l.new(t.outputs['Fac'],c.inputs['Value']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1.; mx.inputs['A'].default_value=srgb(col); l.new(c.outputs['Result'],mx.inputs['B']); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=9; t2.inputs['Detail'].default_value=6; l.new(g.outputs['Position'],t2.inputs['Vector']); ml=n.new('ShaderNodeMath'); ml.operation='MULTIPLY'; l.new(t2.outputs['Fac'],ml.inputs[0]); l.new(r.outputs['Result'],ml.inputs[1]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.02; l.new(ml.outputs[0],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal']); return m
LN=lining(); FL=wet('deck','#5A5C58'); CC=wet('kerb','#77787200'[:7],.8,.25,.8); STL=bump(mat('steel','#6E7678',.42,.6),6,7,.2,.004,col_var=.25,rough_var=.15); DRK=bump(mat('dark','#1C2022',.5,.4),9,6,.2,.003,rough_var=.15); RAIL=mat('railm','#A7ADAE',.22,1.); LMP=emi('strip','#DCEEF4',52.); WL=emi('wall','#FFE3BC',34.); MRK=emi('mark','#9FE2F2',10.)
# ---- 管 ----
p0=math.asin(DK/R); ph=np.linspace(p0,math.pi-p0,81); q=np.arange(S0,S1+.01,2.); v=[cs(a,R*math.cos(t),R*math.sin(t)) for a in q for t in ph]; k=len(ph); f=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(q)-1) for j in range(k-1)]; o=mesh('lining',v,f,LN,smooth=True); ul=o.data.uv_layers.new(name='UVMap'); uv=[(a,t*R) for a in q for t in ph]; li=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',li); ul.data.foreach_set('uv',np.array(uv,np.float32)[li].ravel())
xw=R*math.cos(p0); sweep('deck',[(-xw,DK),(xw,DK)],FL,closed=False)
for sx in(-1,1):
    sweep('kerb',rect(*sorted((sx*5.15,sx*xw)),DK-.02,DK+.55),CC); path('hand',sx*5.30,DK+1.60,.026,STL); path('hand',sx*5.30,DK+1.12,.018,STL)
    for a in np.arange(S0,S1,2.): p=cs(a,sx*5.30,DK+1.08); cyl('hand',.024,1.08,tuple(p),STL,n=10)
    for a in np.arange(2.,S1,8.): p=cs(a,sx*5.13,DK+.40); box('mark',(.05,.42,.07),tuple(p),MRK,rot=(0,0,-a/RB))
    for x0 in(sx*2.9-.8,sx*2.9+.8): sweep('plinth',rect(x0-.22,x0+.22,DK-.02,DK+.12),CC); sweep('rail',[(x0-.07,DK+.12),(x0-.035,DK+.15),(x0-.035,DK+.24),(x0-.038,DK+.28),(x0+.038,DK+.28),(x0+.035,DK+.24),(x0+.035,DK+.15),(x0+.07,DK+.12)],RAIL)
sweep('drain',rect(-.22,.22,DK-.01,DK+.015),DRK)
OX=bump(mat('ox','#B7C4C6',.35,.1),5,6,.1,.004,col_var=.12,rough_var=.12); OC=bump(mat('ochre','#B9832E',.45),5,6,.12,.004,col_var=.18,rough_var=.12); BL=mat('blue','#2C6C9E',.4); 
for x,z,r,m,bm_ in((-6.35,2.35,.55,OX,BL),(-5.55,3.95,.36,OC,DRK),(6.35,2.35,.55,OX,BL),(5.60,3.90,.30,OX,DRK),(4.90,4.70,.22,OC,DRK)):
    path('pipe',x,z,r,m,28)
    for a in np.arange(S0+2,S1,4.): p=cs(a,x,z); cyl('flange',r+.075,.10,tuple(p),STL if int(a/4)%2 else bm_,rot=(math.pi/2,0,-a/RB),n=28)
for sx in(-1,1):
    for j in range(5): path('cable',sx*(7.42-.02*j),.9-.16*j,.034,DRK,6,sag=.10+.04*(j%3))
for a in np.arange(-8,S1,8.):
    d,w=.38,.42; v=[];n=len(ph)
    for t in ph:
        for rr,ds in((R+.02,-w/2),(R-d,-w/2),(R-d,w/2),(R+.02,w/2)): v.append(cs(a+ds,rr*math.cos(t),rr*math.sin(t)))
    mesh('rib',v,[(i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j) for i in range(n-1) for j in range(3)],STL)
    for x,z in((-6.35,2.35),(6.35,2.35),(-5.55,3.95),(5.60,3.90)): u=V((x,0,z)).normalized(); e=u*(R-.1); beam('brk',cs(a,x,z),cs(a,e.x,e.z),.10,.16,(0,1,0),DRK,bev=0)
rn=random.Random(5)
for a in np.arange(-4,S1,8.):
    for t in(math.radians(116),math.radians(64)):
        x,z=(R-.50)*math.cos(t),(R-.50)*math.sin(t); p=cs(a,x,z); rt=(0,math.pi/2-t,-a/RB); on=rn.random()>.13; box('lh',(.30,2.75,.10),tuple(cs(a,(R-.44)*math.cos(t),(R-.44)*math.sin(t))),DRK,rot=rt,bev=.02); box('lamp',(.15,2.6,.05),tuple(p),LMP if on else mat('off','#4A5254',.3),rot=rt)
        beam('lbr',cs(a,x,z),cs(a,(R-.02)*math.cos(t),(R-.02)*math.sin(t)),.06,.3,(0,1,0),DRK,bev=0)
for a in np.arange(0,S1,8.):
    p=cs(a,7.58,-1.35); box('wl',(.05,.16,1.15),tuple(p),WL,rot=(0,0,-a/RB)); box('wh2',(.05,.30,1.35),tuple(cs(a,7.64,-1.35)),DRK,rot=(0,0,-a/RB))
# ---- 列車 ----
CARS=[]
def car(): e=bpy.data.objects.new('car',None); s.collection.objects.link(e); CARS.append(e); return e
def put(e,*os_):
    for o in os_:
        for q in(o if isinstance(o,list) else [o]): q.parent=e
WHT=bump(mat('white','#CDD3D1',.32,coat=.4),3,6,.05,.004,col_var=.10,rough_var=.10); GRN=bump(mat('body','#2E4A55',.38,.2,coat=.5),3,6,.05,.004,col_var=.15,rough_var=.12); RST=bump(mat('hop','#A5681F',.55),2.2,9,.25,.01,col_var=.42,rough_var=.2); BLK=mat('blk','#0B0D0E',.5)
def bogie(e):
    for y in(-3.1,3.1):
        put(e,box('bg',(2.0,1.9,.30),(0,y,.66),DRK,bev=.04))
        for yy in(-.68,.68):
            put(e,cyl('ax',.07,1.7,(0,y+yy,.70),STL,rot=(0,math.pi/2,0),n=12)); [put(e,cyl('wh',.42,.13,(x,y+yy,.70),STL,rot=(0,math.pi/2,0),n=36),cyl('wh',.20,.18,(x*1.06,y+yy,.70),DRK,rot=(0,math.pi/2,0),n=20)) for x in(-.80,.80)]
    put(e,box('fr',(2.62,9.5,.30),(0,0,1.02),DRK,bev=.05)); [put(e,box('st',(.10,.7,.05),(x,y,.62),STL),box('st',(.03,.03,.55),(x,y-.3,.86),STL),box('st',(.03,.03,.55),(x,y+.3,.86),STL)) for x in(1.33,) for y in(-4.2,4.2)]
    put(e,box('cp',(.30,1.2,.22),(0,5.2,.95),DRK))
def decal(name,W_,H_,fn):
    im=Image.new('RGBA',(W_,H_),(0,0,0,0)); fn(ImageDraw.Draw(im),im); p=f'/tmp/{name}_{os.getpid()}.png'; im.save(p); g=bpy.data.images.load(p); g.pack(); m=mat(name,'#FFFFFF',.35); n,l=nodes(m); t=n.new('ShaderNodeTexImage'); t.image=g; b=n['Principled BSDF']; l.new(t.outputs['Color'],b.inputs['Base Color']); l.new(t.outputs['Alpha'],b.inputs['Alpha']); os.remove(p); return m
FT=lambda z,b=True:ImageFont.truetype([p for p in('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/usr/share/fonts/truetype/noto/NotoSansJP-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)][0],z)
# 1両目: 人の車
e=car(); bogie(e); hw=1.44; L=9.5
for sx in(-1,1):
    put(e,box('bd',(.09,L,.98),(sx*hw,0,1.62),GRN,bev=.03),box('bd',(.09,L,.62),(sx*hw,0,3.72),GRN,bev=.03),box('bd',(.10,L,.05),(sx*(hw+.012),0,2.06),emi('line','#FFC98A',1.2)))
    for y in(-4.6,-2.55,-.85,.85,2.55,4.6): put(e,box('bd',(.09,.34 if abs(y)<4 else .42,1.36),(sx*hw,y,2.76),GRN,bev=.02))
    gl=mat('pane','#05080A',.03,alpha=.16,spec=.9); put(e,box('pane',(.012,L-.4,1.32),(sx*(hw-.01),0,2.76),gl))
v=lambda a:(1.49*math.copysign(abs(math.cos(a))**.6,math.cos(a)),4.0+.42*math.copysign(abs(math.sin(a))**.6,math.sin(a))); pr=[v(a) for a in np.linspace(0,math.pi,17)]; n=len(pr); ro=mesh('bd',[(x,y,z) for y in(-L/2,L/2) for x,z in pr],[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],GRN); put(e,ro,box('bd',(1.7,2.4,.30),(0,1.6,4.52),DRK,bev=.05),box('bd',(1.7,1.6,.24),(0,-1.9,4.50),DRK,bev=.05))
IN=mat('inner','#C6A57C',.6); SE=bump(mat('seat','#6E2F22',.8),30,3,.1,.003); put(e,box('in',(2.8,L-.1,.06),(0,0,1.20),mat('ifl','#4A3E33',.5)),box('in',(2.8,L-.1,.05),(0,0,3.98),IN),box('in',(2.8,.06,2.8),(0,L/2-.06,2.6),IN),box('in',(2.8,.06,2.8),(0,-3.1,2.6),IN)); LI=emi('cab','#FFC081',13.); put(e,*[box('cl',(.16,L-2.4,.03),(x,.7,3.93),LI) for x in(-.55,.55)])
for sx in(-1,1): put(e,box('in',(.05,L-.2,.95),(sx*1.38,0,1.62),IN),*([box('se',(.52,7.2,.14),(sx*1.05,.7,1.66),SE,bev=.05),box('se',(.12,7.2,.62),(sx*1.30,.7,1.98),SE,bev=.04)] if sx<0 else []))
put(e,*[cyl('pl',.018,2.7,(x,y,2.6),STL,n=10) for x in(-.62,.62) for y in(-2.4,-.2,2.0,4.0)])
sit=dict(kn=(.054,.235,.300),an=(.056,.225,.06),toe=(.060,.33,.025),kn2=(-.054,.235,.300),an2=(-.056,.225,.06),toe2=(-.060,.33,.025),hip=(.045,.02,.31),hip2=(-.045,.02,.31))
for i,(x,y,fc,kd,cl) in enumerate(((.86,-1.75,-1.2,'man','#1E2A33'),(.30,-1.1,-2.6,'woman','#7A3B30'),(.92,-.05,-1.7,'woman','#40464A'),(-.35,.6,2.8,'man','#2A2F3A'),(.95,1.55,-1.5,'man','#5B4A2E'),(.92,2.15,-1.4,'kid','#8A3B2A'),(.35,2.9,-.6,'man','#22303A'),(.90,3.75,-2.2,'woman','#2E3E4A'))): put(e,human((x,y,1.23),{'man':1.74,'woman':1.62,'kid':1.18}[kd],fc,kd,cl,'#1A1D22',seed=i+2,res=.013,name='pp',pose=dict(el=(.150,.05,.80),wr=(.10,.06,.95)) if i in(0,3) else None))
# 先頭: 傾いた窓と前照灯
fp=[(-4.72,1.10),(-5.05,1.25),(-5.18,1.75),(-5.10,2.25),(-4.62,3.75),(-4.3,4.25),(-4.2,4.42)]; v=[];xs=[-1.49,-1.40,-1.15,0,1.15,1.40,1.49]; off=[.55,.22,.05,0,.05,.22,.55]
for x,dy in zip(xs,off): v+=[(x,min(y+dy,-4.1),z) for y,z in fp]
k=len(fp); o=mesh('hd',v,[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(len(xs)-1) for j in range(k-1)],GRN,smooth=True); put(e,o); ws=[]
for x,dy in zip([-1.22,-1.0,0,1.0,1.22],[.09,.02,-.02,.02,.09]): ws+=[(x,-5.05+dy,2.42),(x,-4.655+dy,3.62)]
put(e,mesh('ws',ws,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(4)],mat('wsm','#030608',.04,spec=1.,coat=1.),smooth=True)); HL=emi('hl','#FFF3DC',240.)
for x in(-.98,.98): put(e,cyl('hr',.20,.10,(x,-5.12,1.62),STL,rot=(math.pi/2,0,0),n=32),cyl('hl',.13,.03,(x,-5.19,1.62),HL,rot=(math.pi/2,0,0),n=32))
put(e,box('sk',(2.7,.12,.45),(0,-4.95,.80),OC,bev=.03)); SP=[]
for x in(-.98,.98): l_=light('SPOT','spot',(x,-5.26,1.62),1900,'#FFF0D8',.12,target=(x*1.4+1.0,-22,.2),spot=62,blend=.7); l_.parent=e; SP.append(l_)
# 2両目: 酸素
e=car(); bogie(e); rr=1.30; pf=[(.001,-4.05)]+[(rr*math.sin(a),-3.55-.5*math.cos(a)) for a in np.linspace(.15,math.pi/2,9)]+[(rr*math.sin(a),3.55+.5*math.cos(a)) for a in np.linspace(math.pi/2,.15,9)]+[(.001,4.05)]
o=lathe('tk',pf,WHT,96); o.rotation_euler=(math.pi/2,0,0); o.location=(0,0,2.52); put(e,o)
def dc(d,im): d.rectangle((0,0,2400,1200),fill=(0,0,0,0)); d.text((760,120),'O',font=FT(640),fill=(16,62,104,255)); d.text((1270,520),'2',font=FT(360),fill=(16,62,104,255)); d.text((1560,560),'酸素',font=FT(190),fill=(16,62,104,255)); d.rectangle((0,985,2400,1075),fill=(28,96,146,255)); d.rectangle((0,1100,2400,1118),fill=(28,96,146,255))
dm=decal('o2',2400,1200,dc); na=24; v=[];uv=[]
for i in range(2):
    for j in range(na+1): a=math.radians(-52+104*j/na); v.append(((rr+.006)*math.cos(a),(-3.3+6.6*i),2.52+(rr+.006)*math.sin(a))); uv.append((i,j/na))
o=mesh('dc',v,[(j,na+1+j,na+2+j,j+1) for j in range(na)],dm,smooth=True); ul=o.data.uv_layers.new(name='UVMap'); [setattr(ul.data[i],'uv',uv[lp.vertex_index]) for i,lp in enumerate(o.data.loops)]; put(e,o)
for y in(-3.5,-1.2,1.2,3.5): put(e,box('sd',(2.5,.24,.62),(0,y,1.42),DRK,bev=.02),lathe('bnd',[(rr+.01,-.05),(rr+.03,-.05),(rr+.03,.05),(rr+.01,.05)],STL,72)); b_=[q for q in e.children if q.name.startswith('bnd')][-1]; b_.rotation_euler=(math.pi/2,0,0); b_.location=(0,y,2.52)
put(e,box('wk',(.5,7.6,.04),(0,0,3.93),STL),*[tube('hr2',[(x,-3.8,4.5),(x,3.8,4.5)],.018,STL,8) for x in(-.27,.27)],*[cyl('hr2',.016,.6,(x,y,4.2),STL,n=8) for x in(-.27,.27) for y in np.linspace(-3.8,3.8,6)])
for x in(-.5,.1,.6): put(e,tube('pp2',spl([(x,-4.0,2.2),(x,-4.35,2.1),(x+.1,-4.42,1.6),(x+.1,-4.3,1.25)],6),.05,STL,10),cyl('vl',.13,.03,(x,-4.5,1.95),mat('red','#A02A1C',.4),rot=(math.pi/2,0,0),n=20))
# 3、4両目: 海底の鉱石
from mathutils import noise as mn
NOD=bump(mat('nod','#2A211B',.62,spec=.6),14,6,.5,.012,col_var=.35,rough_var=.15); rg=random.Random(9); shp=[]
for k in range(6):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for v_ in bm.verts: c=v_.co.copy(); v_.co=c*(1+.28*mn.noise(c*1.3+V((k*9,0,0)))+.10*mn.noise(c*4+V((0,k*7,0)))); v_.co.z*=.78
    me=bpy.data.meshes.new('nod'); bm.to_mesh(me); bm.free(); me.materials.append(NOD); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); shp.append(me)
for c in range(2):
    e=car(); bogie(e)
    for sx in(-1,1):
        put(e,box('hp',(.07,8.9,.95),(sx*1.34,0,1.64),RST,rot=(0,sx*.07,0)),box('hp',(.16,9.0,.14),(sx*1.40,0,2.12),RST,bev=.03)); [put(e,box('hp',(.11,.12,.95),(sx*1.40,y,1.64),RST,rot=(0,sx*.07,0),bev=.015)) for y in np.linspace(-4.3,4.3,9)]
    for y in(-4.42,4.42): put(e,box('hp',(2.7,.07,.95),(0,y,1.64),RST),box('hp',(2.95,.14,.14),(0,y,2.12),RST,bev=.03))
    hz=lambda x,y:2.02+1.12*max(0,1-abs(x/1.35)**1.7)*(1-.75*abs(y/4.4)**2.6)*(.86+.14*math.cos(y*2.9+c))+.16*mn.noise(V((x*1.2,y*.9,c*5)))
    nx,ny=14,44; v=[(-1.3+2.6*i/nx,-4.35+8.7*j/ny,hz(-1.3+2.6*i/nx,-4.35+8.7*j/ny)-.10) for j in range(ny+1) for i in range(nx+1)]; put(e,mesh('ore',v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],NOD,smooth=True))
    for _ in range(780): x,y=rg.uniform(-1.26,1.26),rg.uniform(-4.3,4.3); r=rg.uniform(.07,.21); o=bpy.data.objects.new('nd',shp[rg.randrange(6)]); s.collection.objects.link(o); o.location=(x,y,hz(x,y)-.10+r*.45); o.scale=(r,r*rg.uniform(.8,1.2),r); o.rotation_euler=(rg.uniform(-.5,.5),rg.uniform(-.5,.5),rg.uniform(0,6.28)); o.parent=e
    if c==1: put(e,*[cyl('tl',.10,.05,(x,4.80,1.5),emi('tail','#FF2A12',60.),rot=(math.pi/2,0,0),n=20) for x in(-1.0,1.0)])
# ---- 動き ----
VC=5.; vz=lambda t:38.5-13.4*t
cam=camera((0,0,0),(0,1,0),21.5); info={'cam':[],'hl':[],'lens':21.5,'sw':36.,'F':[F0,F1,ST]}; cam.rotation_mode='XYZ'
sh=lambda t,a:.55*math.sin(t*1.9+a)+.3*math.sin(t*4.7+a*2.1)+.15*math.sin(t*9.7+a*3.3)
def state(f):
    t=f/24; q=VC*t; a=q/RB; p=cs(q,2.45+.015*sh(t,1),DK+2.60+.012*sh(t,4)); cam.location=p; k=min(1,max(0,(t-3.8)/2.)); k=k*k*(3-2*k); yaw=-a+math.radians(12.5-7.*k)+.0022*sh(t,2); cam.rotation_euler=(math.pi/2-math.radians(.8)+.0020*sh(t,3),0,yaw)
    for i,e in enumerate(CARS): u=q+vz(t)+5.2+i*10.6; e.location=cs(u,-2.9,DK); e.rotation_euler=(0,.0020*sh(t+i*.4,5),-u/RB)
for f in range(-1,141):
    state(f)
    for o in [cam]+CARS: o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
import json
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
try: s.render.motion_blur_position='START'
except Exception: s.cycles.motion_blur_position='START'
for f in range(0,140):
    s.frame_set(f); bpy.context.view_layer.update(); info['cam'].append([list(r) for r in cam.matrix_world]); info['hl'].append([[list(l_.matrix_world.translation),list((l_.matrix_world.to_3x3()@V((0,0,-1))))] for l_ in SP])
info['lamps']=[list(o.location) for o in s.objects if o.name.startswith('lamp') and o.data.materials[0].name.startswith('emi_')]; json.dump(info,open('/tmp/chk/tun_check.json','w'))
s.render.resolution_x=W; s.render.resolution_y=h; s.render.resolution_percentage=100; s.cycles.samples=spp; vl=bpy.context.view_layer; vl.use_pass_z=True; im=s.render.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.color_depth='16'; im.exr_codec='DWAA'
print('三角',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),flush=True)

# ---- ここから: パソコンのBlenderで描くための保存 ----
im=s.render.image_settings; im.media_type='IMAGE'; im.file_format='OPEN_EXR'; im.color_mode='RGB'; im.color_depth='16'; im.exr_codec='DWAA'
s.frame_start=0; s.frame_end=139; s.render.fps=24; s.render.use_persistent_data=True; s.render.resolution_x=1920; s.render.resolution_y=1080
print('bounces',s.cycles.max_bounces,'samples',s.cycles.samples,'denoise',s.cycles.use_denoising,s.cycles.denoiser,'adaptive',s.cycles.use_adaptive_sampling,s.cycles.adaptive_threshold,'view',s.view_settings.view_transform,'objs',len(s.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/chk/tun1920.blend',compress=True); print('保存',os.path.getsize('/tmp/chk/tun1920.blend')/1e6,'MB',round(time.time()-T00,1),'s')
