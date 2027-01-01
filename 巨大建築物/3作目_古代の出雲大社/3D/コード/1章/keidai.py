"""いまの出雲大社の境内。南(手前)が-Y、東(右)が+X。本殿の中心が原点。寸法は、高さ24m、柱間10.9mのほかは目安"""
from base import *
def bark():
    """檜皮: 横に細かく重なった筋"""
    m=bpy.data.materials.new('檜皮'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.85; uv=n.new('ShaderNodeAttribute'); uv.attribute_name='sl'
    def noi(sc,d,s=1.): mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; l.new(uv.outputs['Vector'],mp.inputs['Vector']); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s; t.inputs['Detail'].default_value=d; l.new(mp.outputs[0],t.inputs['Vector']); return t
    t=noi((3.,22.,1),4); t2=noi((.5,.35,1),4); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.3; e[1].position=.72; e[0].color=lin('#2B221B'); e[1].color=lin('#75624E'); l.new(t.outputs[0],r.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['B'].default_value=lin('#4C5038'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.52; mr.inputs['From Max'].default_value=.8; mr.inputs['To Max'].default_value=.55; l.new(t2.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],mx.inputs['Factor']); l.new(r.outputs[0],mx.inputs['A']); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.05; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return fogged(m)
HB=bark(); COP=flat('銅','#3A3F39',.5,.35,3,.3,'#596056'); GOLD=flat('金具','#A8803A',.35,.9)
AX=wood('木x','#4A4037','#988672',0,.66); AY=wood('木y','#4A4037','#988672',1,.66); AZ=wood('木z','#463C33','#938069',2,.66,.8)
def stone(name,c1,c2,ns=7.,rough=.72):
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); at=n.new('ShaderNodeAttribute'); at.attribute_name='rnd'
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=ns; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.72; l.new(tc.outputs['Object'],t.inputs['Vector']); t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=.5; t2.inputs['Detail'].default_value=4; l.new(tc.outputs['Object'],t2.inputs['Vector']); sp=n.new('ShaderNodeTexNoise'); sp.inputs['Scale'].default_value=140; sp.inputs['Detail'].default_value=2; l.new(tc.outputs['Object'],sp.inputs['Vector'])
    a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.45; l.new(sp.outputs[0],a.inputs[0]); a2=n.new('ShaderNodeMath'); a2.operation='MULTIPLY'; a2.inputs[1].default_value=.55; l.new(t.outputs[0],a2.inputs[0]); l.new(a2.outputs[0],a.inputs[2]); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[1].position=.64; e[0].color=lin(c1); e[1].color=lin(c2); l.new(a.outputs[0],r.inputs[0])
    hv=n.new('ShaderNodeHueSaturation'); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=.42; q.inputs[2].default_value=.58; l.new(at.outputs['Fac'],q.inputs[0]); q2=n.new('ShaderNodeMath'); q2.operation='MULTIPLY_ADD'; q2.inputs[1].default_value=.6; l.new(t2.outputs[0],q2.inputs[0]); l.new(q.outputs[0],q2.inputs[2]); l.new(q2.outputs[0],hv.inputs['Value']); l.new(r.outputs[0],hv.inputs['Color']); l.new(hv.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.012; l.new(a.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.65; mr.inputs['To Min'].default_value=rough-.3; mr.inputs['To Max'].default_value=rough+.12; l.new(t2.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],b.inputs['Roughness']); return fogged(m)
ST=stone('敷石','#6E6B64','#B3AEA2'); ST2=stone('基壇','#5B5A55','#99968C',5.); RED=stone('赤い石','#8E3527','#C4604A',9.,.62)
ax,ay,az,cop,gold,st,st2,red=B('ax',AX),B('ay',AY),B('az',AZ),B('cop',COP),B('gold',GOLD),B('st',ST),B('st2',ST2),B('red',RED)
exec(open("parts.py").read())
class Roof:
    def __init__(s,mat=None): s.v=[];s.u=[];s.f=[];s.m=mat or HB
    def sheet(s,fn,nu,nv,th=.55):
        """fn(u,w)->点。u:棟から軒、w:-1..1。厚みをつけて裏と端を閉じる"""
        o=len(s.v); W=nv+1
        for dz in(0,-th):
            for i in range(nu+1):
                for j in range(W): p,uv=fn(i/nu,-1+2*j/nv); s.v.append((p[0]+OFF[0].x,p[1]+OFF[0].y,p[2]+dz*(1 if i else .6)+OFF[0].z)); s.u.append((uv[0],uv[1],0))
        b=o+(nu+1)*W; q=[]
        for i in range(nu):
            for j in range(nv): q+=[(o+i*W+j,o+i*W+j+1,o+(i+1)*W+j+1,o+(i+1)*W+j),(b+i*W+j,b+(i+1)*W+j,b+(i+1)*W+j+1,b+i*W+j+1)]
            for j in(0,nv): q.append((o+i*W+j,o+(i+1)*W+j,b+(i+1)*W+j,b+i*W+j))
        for j in range(nv): q.append((o+nu*W+j,o+nu*W+j+1,b+nu*W+j+1,b+nu*W+j))
        s.f+=q
    def done(s):
        me=bpy.data.meshes.new('檜皮屋根'); me.from_pydata(s.v,[],s.f); at=me.attributes.new('sl','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array(s.u,np.float32).ravel()); me.materials.append(s.m); me.update(); ob=bpy.data.objects.new('檜皮屋根',me); S.collection.objects.link(ob)
        bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode='OBJECT'); ob.select_set(False)
rf=Roof(); rc=Roof(CPR); rk=Roof(CPK)
def gable(cx,cy,zr,ze,ex,el,along,curve=.55,th=.55,lift=.5,nu=24,nv=40,rr=None):
    """切妻。zr:棟 ze:軒 ex:棟から軒までの水平 el:棟の半分の長さ along:'x'か'y'(棟の向き)"""
    for sg in(-1,1):
        def fn(u,w):
            z=zr-(zr-ze)*(u*(1+curve)-curve*u*u)+lift*abs(w)**4*(.35+.65*u); a=sg*ex*u; b=w*(el+.25*(1-u)); return ((cx+a,cy+b,z) if along=='y' else (cx+b,cy+a,z)),(b,u*math.hypot(ex,zr-ze))
        (rr or rf).sheet(fn,nu,nv,th)
    return lambda u:zr-(zr-ze)*(u*(1+curve)-curve*u*u)
# ---- 本殿(八足門の42m北。八足門より内は、石段の分だけ高い) ----
H1=1.2; at_(0,12,H1)
G0=.9; FZ=5.0; HP=5.45; WT=10.6; ZR=19.6; ZE=10.9; EX_=9.3; EL_=9.4
for i,(e,z) in enumerate(((9.6,.45),(9.0,G0))): st2.box((0,0,z-.25),(2*e,2*e,.5),bev=.05)
for x in(-HP,0,HP):
    for y in(-HP,0,HP): r_={(0,0):.55,(0,-HP):.44,(0,HP):.44}.get((x,y),.40); az.log((x,y,G0-.05),(x,y,WT+(5.6 if x==0 and y else 0)),r_,r_*.96,24); st2.log((x,y,G0-.1),(x,y,G0+.22),r_+.28,r_+.22,20,1,0)
for z,w in((FZ-.35,.55),(WT-.25,.6),(FZ+3.6,.32)):
    for t in(-HP,HP): ax.box((0,t,z),(2*HP+1.5,w*.7,w)); ay.box((t,0,z),(w*.7,2*HP+1.5,w))
V_=8.1
for i in range(34): t=-V_+(i+.5)*2*V_/34; ay.box((t,0,FZ-.02),(2*V_/34-.012,2*V_,.14),bev=.015)
for a in(-1,1): ax.box((0,a*(V_-.15),FZ-.25),(2*V_,.3,.36)); ay.box((a*(V_-.15),0,FZ-.25),(.3,2*V_,.36))
for k in range(7):
    t=-V_+.3+k*(2*V_-.6)/6
    for a in(-1,1): az.box((t,a*(V_-.3),(G0+FZ)/2-.2),(.26,.26,FZ-G0)); az.box((a*(V_-.3),t,(G0+FZ)/2-.2),(.26,.26,FZ-G0))
SX=HP/2; SW=1.9                                                  # 階段は正面の右寄り
for k in range(9):
    t=-V_+.15+k*(2*V_-.3)/8
    for a,(x,y) in enumerate(((t,-V_+.12),(t,V_-.12),(-V_+.12,t),(V_-.12,t))):
        if a==0 and abs(x-SX)<SW: continue
        az.box((x,y,FZ+.55),(.15,.15,1.15)); gold.box((x,y,FZ+1.17),(.18,.18,.12),bev=.05)
for z,w in((1.0,.16),(.62,.09),(.25,.10)):
    for a in(-1,1): ay.box((a*(V_-.12),0,FZ+z),(w,2*V_+.3,w))
    ax.box((0,V_-.12,FZ+z),(2*V_+.3,w,w)); l_=SX-SW+V_; ax.box((-V_+l_/2,-V_+.12,FZ+z),(l_,w,w)); l_=V_-SX-SW; ax.box((V_-l_/2,-V_+.12,FZ+z),(l_,w,w))
for i in range(11):                                                # 板壁
    z=FZ+.4+i*(WT-FZ-.6)/11; h_=(WT-FZ-.6)/11
    for a in(-1,1): ay.box((a*HP,0,z),(.14,2*HP-.7,h_-.015),bev=.02)
    ax.box((0,HP,z),(2*HP-.7,.14,h_-.015),bev=.02); ax.box((-HP/2,-HP,z),(HP-.7,.14,h_-.015),bev=.02)
for k in range(2): az.box((SX+(-1.1+2.2*k),-HP-.02,FZ+2.0),(2.1,.12,3.7)); [ax.box((SX+(-1.1+2.2*k),-HP-.1,FZ+.5+q*.95),(2.1,.08,.14)) for q in range(4)]; [gold.box((SX+(-1.1+2.2*k)+u,-HP-.12,FZ+q),(.26,.07,.26),bev=.05) for u in(-.85,.85) for q in(.55,3.5)]
ax.box((SX,-HP-.02,FZ+4.6),(4.6,.12,.9))
hz=gable(0,0,ZR,ZE,EX_,EL_,'y',.42,.75,.65,40,60)
for y in(-HP,HP):
    for i in range(14): z=WT+.3+i*.56; w=2*EX_*max(0,min(u for u in np.linspace(0,1,80) if hz(u)<=z+1.3)) if z<ZR-1.6 else 0; w and ax.box((0,y,z),(max(.3,min(2*HP+.5,w-2.3)),.13,.55),bev=.02)
for y in(-EL_-.12,EL_+.12):
    for sg in(-1,1):
        pts=[V((sg*EX_*u,y,hz(u)-.35+.65*(.35+.65*u))) for u in np.linspace(0,1,12)]
        for p,q in zip(pts[:-1],pts[1:]): d_=q-p; grn.box((p+q)/2,(d_.length+.06,.2,.62),ry=-math.atan2(d_.z,d_.x),bev=.02)
        a=math.radians(50); ln=7.4; zc=24.0-math.sin(a)*ln/2-.16; o_=(ZR+.9-zc)/math.sin(a); c_=V((sg*(-o_)*math.cos(a),y*.94+sg*.15,zc)); blk.box(c_,(ln,.2,.5),ry=-sg*a); q=c_+V((sg*math.cos(a),0,math.sin(a)))*(ln/2-.15); gold.box(q,(.34,.24,.54),ry=-sg*a)
blk.box((0,0,ZR+.42),(1.5,2*EL_+1.1,.62)); blk.box((0,0,ZR+.8),(1.9,2*EL_+1.3,.16)); onigawara(0,-EL_-.6,ZR+.1,1.25); [blk.log((-2.6,y,ZR+1.25),(2.6,y,ZR+1.25),.42,.42,24) for y in(-5.4,0,5.4)]
for y in(-7.6,-2.5,2.5,7.6):
    for x in(-HP,HP): ax.box((x*1.18,y,WT+.05),(2.6,.24,.3))
barge(0,-EL_-.22,hz,EX_,.65,grn,.1,((.02,.20,6.),(.50,.56,5.),(.82,.99,6.)),up=.35)
for k in range(9): az.box((-HP/2-2.1+k*.525,-HP-.10,FZ+2.0),(.05,.05,3.4),bev=.005); ax.box((-HP/2,-HP-.10,FZ+.4+k*.4),(4.4,.05,.05),bev=.005)   # 左の間は蔀戸
# 階段と向拝
n_=15
for i in range(n_): t=(i+.5)/n_; ax.box((SX,-V_-.1-(1-t)*5.4,G0-.3+(FZ-G0+.25)*(i+1)/n_),(3.2,.40,.22),bev=.03); ax.box((SX,-V_+.08-(1-t)*5.4,G0-.45+(FZ-G0+.25)*(i+1)/n_),(3.2,.05,.3),bev=.01)
th_=math.atan2(FZ-G0+.2,5.4); L_=math.hypot(FZ-G0+.2,5.4)
for a in(-1,1):
    ay.box((SX+a*1.7,-V_-2.8,G0-.35+(FZ-G0)/2),(.24,L_,.55),rx=th_); ay.box((SX+a*1.7,-V_-2.8,G0+.95+(FZ-G0)/2),(.14,L_,.14),rx=th_); az.box((SX+a*2.3,-V_-5.9,4.0),(.42,.42,6.9)); st2.box((SX+a*2.3,-V_-5.9,.5),(.8,.8,.5))
    for k in range(5): t=(k+.5)/5; az.box((SX+a*1.7,-V_-.1-(1-t)*5.4,G0+.3+(FZ-G0)*t),(.14,.14,1.2))
ax.box((SX,-V_-5.9,7.2),(6.2,.34,.5)); st2.box((SX,-V_-3.4,.2),(6.6,7.6,.4))
def kh(u,w): b=w*3.4; return (SX+b,-HP-1.6-u*9.8,10.6-3.1*(u*1.25-.25*u*u)+.25*abs(w)**4),(b,u*10)
rf.sheet(kh,20,20,.4)
# ---- 楼門、瑞垣、八足門、回廊 ----
def fence(x0,y0,x1,y1,h,roof=True,sp=2.4):
    d=V((x1-x0,y1-y0,0)); ln=d.length; al='x' if abs(d.x)>abs(d.y) else 'y'; k=max(1,round(ln/sp)); c_=((x0+x1)/2,(y0+y1)/2); P_=ax if al=='x' else ay; bz_=lambda a,b,z:((a,b,z) if al=='x' else (b,a,z)); m_,f_=(c_[0],c_[1]) if al=='x' else (c_[1],c_[0])
    for i in range(k+1): q=m_-ln/2+i*ln/k; az.box(bz_(q,f_,h/2),(.24,.24,h)); st2.box(bz_(q,f_,.1),(.5,.5,.3))
    for z,w in((.45,.2),(h*.55,.16),(h-.12,.24)): P_.box(bz_(m_,f_,z),((ln,.16,w) if al=='x' else (.16,ln,w)))
    np_=int(ln/.17)
    for i in range(np_): q=m_-ln/2+(i+.5)*ln/np_; az.box(bz_(q,f_+.02,h*.5+.15),((.125,.045,h-.7) if al=='x' else (.045,.125,h-.7)),bev=.01)
    if roof: gable(c_[0],c_[1],h+.95,h+.12,1.05,ln/2+.3,al,.3,.16,.06,6,max(8,int(ln/3))); cop.box(bz_(m_,f_,h+1.02),((ln+.6,.3,.22) if al=='x' else (.3,ln+.6,.22)))
def gate(y,w,d,hp,hr,ze,ov,up=0):
    for i in range(4):
        x=-w/2+i*w/3
        for q in((-d/2,0,d/2)): az.log((x,y+q,.1),(x,y+q,hp),.24,.22,18); st2.log((x,y+q,0),(x,y+q,.25),.42,.36,16,1,0)
    for q in(-d/2,0,d/2): ax.box((0,y+q,hp-.2),(w+1.2,.26,.42)); ax.box((0,y+q,hp-1.0),(w+.4,.18,.28))
    for x in(-w/2,-w/6,w/6,w/2): ay.box((x,y,hp-.2),(.26,d+1.,.42))
    for s_ in(-1,1):
        for i in range(10): az.box((s_*(w/6+(i+.5)*w/30),y,hp/2-.3),(w/30-.01,.08,hp-1.3),bev=.01)
        az.box((s_*w/12,y+.02,hp/2-.35),(w/6-.05,.1,hp-1.2))
        for q in range(4): ax.box((s_*w/12,y-.06,.6+q*(hp-1.8)/3),(w/6-.1,.06,.12)); gold.box((s_*w/12-s_*w/15,y-.08,.6+q*(hp-1.8)/3),(.2,.06,.2),bev=.04)
    if up:
        ax.box((0,y,hp+.1),(w+2.4,d+2.2,.2)); 
        for x in np.linspace(-w/2-1,w/2+1,9): az.box((x,y-d/2-1.,hp+.6),(.11,.11,.9))
        for z in(.55,1.0): ax.box((0,y-d/2-1.,hp+z),(w+2.3,.1,.1))
        for i in range(9): ax.box((0,y-d/2,hp+.4+i*(up-.5)/9),(w-.2,.12,(up-.5)/9-.012),bev=.01); [ay.box((s_*(w/2-.1),y,hp+.4+i*(up-.5)/9),(.12,d,(up-.5)/9-.012),bev=.01) for s_ in(-1,1)]
        for x in np.linspace(-w/2,w/2,4): az.log((x,y-d/2,hp),(x,y-d/2,hp+up),.2,.19,14)
    z0=hp+up; [ax.box((0,y+a*(d/2+.9*q),z0+.12+.22*q),(w+1.8,.2,.24)) for a in(-1,1) for q in range(2)]
    n=int((w+2*ov)/.42); [ay.box((-(w/2+ov)+(i+.5)*(w+2*ov)/n,y,ze+.32),(.1,d+2*ov-.2,.12),bev=.01) for i in range(n)]
    gable(0,y,hr,ze,d/2+ov,w/2+ov,'x',.45,.42,.55,20,40); cop.box((0,y,hr+.22),(w+2*ov+.3,.7,.42)); 
    for s_ in(-1,1):
        for i in range(6): z=z0+.4+i*.4; ww=(d+1.4)*(1-i/6.5); ay.box((s_*w/2,y,z),(.12,ww,.39),bev=.01)
FX=17.; RY=-23.; YY=-31.
gate(RY,7.2,4.2,4.0,10.6,7.6,2.0,2.9)
fence(-FX,RY+3,-FX,17,3.3); fence(FX,RY+3,FX,17,3.3); fence(-FX,17,FX,17,3.3); fence(-8.4,RY,-4.6,RY,3.3); fence(4.6,RY,8.4,RY,3.3)
def shed(cx,cy,w,d,h,zr,al='y',chigi=0,ov=1.3):
    """板壁の小さな社殿。al:棟の向き"""
    for a in(-1,1):
        for q in np.linspace(-d/2,d/2,max(2,round(d/2.4)+1)): az.box((cx+a*w/2,cy+q,h/2),(.26,.26,h))
        for q in np.linspace(-w/2,w/2,max(2,round(w/2.4)+1)): az.box((cx+q,cy+a*d/2,h/2),(.26,.26,h))
    for i in range(int((h-.7)/.31)):
        z=.75+i*.31; [ay.box((cx+a*w/2,cy,z),(.10,d-.1,.30),bev=.01) for a in(-1,1)]; [ax.box((cx,cy+a*d/2,z),(w-.1,.10,.30),bev=.01) for a in(-1,1)]
    e=w/2+ov if al=='y' else d/2+ov; l_=(d/2 if al=='y' else w/2)+ov*.8; f=gable(cx,cy,zr,h+.15,e,l_,al,.42,.32,.25,16,24); st2.box((cx,cy,.12),(w+1.,d+1.,.3))
    for i in range(int((zr-h-.9)/.31)):
        z=h+.2+i*.31; ww=2*e*max(0,min([u for u in np.linspace(0,1,60) if f(u)<=z+.75] or [0]))
        for a in(-1,1): (ax.box((cx,cy+a*d/2,z),(min(w,ww),.1,.30),bev=.01) if al=='y' else ay.box((cx+a*w/2,cy,z),(.1,min(d,ww),.30),bev=.01)) if ww>.2 else 0
    cop.box((cx,cy,zr+.18),((.6,2*l_+.3,.36) if al=='y' else (2*l_+.3,.6,.36)))
    if chigi:
        for q in(-l_*.72,l_*.72):
            for sg in(-1,1): cop.box((cx+sg*.55,cy+q+sg*.06,zr+.85),(2.4,.12,.26),ry=-sg*math.radians(48))
        for q in(-.8,.8): cop.log((cx-.9,cy+q,zr+.5),(cx+.9,cy+q,zr+.5),.17,.17,12,1,0)
shed(-12.4,RY+.5,6.4,7.6,3.9,7.6); shed(12.4,RY+.5,6.4,7.6,3.9,7.6)      # 神饌所
shed(-23.,-7,4.,5.,4.2,8.,'y',1); shed(22.5,-6,4.4,5.4,4.4,8.4,'y',1); shed(29.,-6,4.4,5.4,4.4,8.4,'y',1); shed(-25,-35.5,8.,4.,3.4,6.2,'x'); shed(27.5,-33,8.,4.,3.4,6.2,'x')
at_(0,0,H1)
gate(YY,8.6,4.4,3.9,8.3,4.9,2.0)
# 八足門の正面: 板壁と六角の紋、流水の彫刻、提灯、白い布
yf=YY-2.2
for s_ in(-1,1):
    for i in range(8): dx_.box((s_*8.6/3,yf+.02,.28+i*.33),(8.6/3-.40,.10,.325),bev=.012)
    hexa(grn,(s_*8.6/3,yf-.04,1.75),.40,.05); hexa(brz,(s_*8.6/3,yf-.085,1.75),.24,.03); lantern(s_*8.6/6,yf-.55,2.75,.95); az.box((s_*8.6/6,yf-.30,2.86),(.09,.7,.09)); cop.box((s_*8.6/6,yf-.55,2.95),(.95,.7,.05),rx=.0)
for i in range(3): crv.box((-8.6/3+i*8.6/3,yf-.02,3.02),(8.6/3-.42,.14,.44),bev=.03)
ax.box((0,yf,2.72),(8.6,.22,.16)); ax.box((0,yf-.02,3.36),(9.4,.3,.24))
for x in(-4.3,-8.6/6,8.6/6,4.3):
    for k in range(3): ax.box((x,yf-.15*k,3.62+.20*k),(.55+.34*k,.30,.14)); ay.box((x,yf-.10-.16*k,3.62+.20*k),(.20,.6+.3*k,.14))
for x in np.linspace(-4.3,4.3,31): ay.box((x,yf-.7,4.30),(.10,1.7,.12),bev=.01)
P_=[[(x,yf+.25+.05*math.sin(x*9),2.62-u*(.35+1.35*((x+1.2)/2.4)**1.6 if x<1.15 else 1.6)) for u in np.linspace(0,1,8)] for x in np.linspace(1.2,-1.2,22)]; whi.add([p for q in P_ for p in q],[(i*8+j,i*8+j+1,(i+1)*8+j+1,(i+1)*8+j) for i in range(21) for j in range(7)],.5,True)
for i in range(17): az.box((-1.2+i*.15,yf+.1,.50),(.05,.05,.8),bev=.005)
for z in(.12,.9): ax.box((0,yf+.1,z),(2.5,.10,.09))
def hall(x0,x1):                                                   # 八足門の左右の回廊
    c_=(x0+x1)/2; w=x1-x0; k=round(w/2.3); az_=[x0+i*w/k for i in range(k+1)]
    for x in az_: az.box((x,YY-1.6,1.9),(.26,.26,3.8)); st2.box((x,YY-1.6,.1),(.6,.6,.35))
    for z,h_ in((.55,.22),(2.0,.16),(3.6,.34)): ax.box((c_,YY-1.6,z),(w,.18,h_))
    ax.box((c_,YY-1.55,.24),(w,.10,.5))
    m_=int(w/.15); [az.box((x0+(i+.5)*w/m_,YY-1.58,2.75),(.055,.055,1.5),bev=.008) for i in range(m_)]; ax.box((c_,YY-1.5,1.25),(w,.1,1.3)); ax.box((c_,YY-1.40,2.7),(w,.04,1.5)); 
    n=int((w+1)/.42); [ay.box((x0-.5+(i+.5)*(w+1)/n,YY,4.02),(.09,5.6,.11),bev=.01) for i in range(n)]
    gable(c_,YY,6.3,3.95,2.95,w/2+.5,'x',.4,.3,.12,14,40); cop.box((c_,YY,6.45),(w+1.1,.5,.34))
hall(-33,-7.4); hall(7.4,33); fence(-33,YY,-33,30,3.); fence(33,YY,33,30,3.); fence(-33,30,33,30,3.); fence(-7.4,YY-1.6,-4.4,YY-1.6,2.7); fence(4.4,YY-1.6,7.4,YY-1.6,2.7)
# 観祭楼: 東の廻廊の上の二階
K0,K1_=9.,23.5; kc=(K0+K1_)/2
for x in np.linspace(K0,K1_,8): [az.box((x,YY+q,5.7),(.24,.24,3.2)) for q in(-2.1,2.1)]
for i in range(6): [ax.box((kc,YY+q,4.7+i*.3),(K1_-K0,.09,.29),bev=.01) for q in(-2.1,2.1)]; [ay.box((x,YY,4.7+i*.3),(.09,4.2,.29),bev=.01) for x in(K0,K1_)]
n_=int((K1_-K0)/.15); [az.box((K0+(i+.5)*.15,YY-2.16,6.75),(.05,.05,.8),bev=.006) for i in range(n_)]
for z,w in((4.6,.2),(6.35,.14),(7.2,.26)): ax.box((kc,YY-2.15,z),(K1_-K0+.6,.2,w))
for z in(5.15,5.5): ax.box((kc,YY-2.75,z),(K1_-K0+1.,.08,.08))
for x in np.linspace(K0-.4,K1_+.4,12): az.box((x,YY-2.75,5.1),(.09,.09,.9))
ax.box((kc,YY-2.5,4.62),(K1_-K0+1.2,.9,.12)); gable(kc,YY,10.0,7.35,3.9,(K1_-K0)/2+1.4,'x',.45,.36,.35,18,40); cop.box((kc,YY,10.2),(K1_-K0+3.1,.6,.4))
for s_ in(-1,1):
    for i in range(6): ay.box((kc+s_*(K1_-K0)/2,YY,7.4+i*.3),(.1,5.2*(1-i/6.4),.29),bev=.01)
at_()
# 石垣と石段
for s_ in(-1,1):
    z=0
    for h_ in(.42,.40,.38):
        x=7.2
        while x<33.4: w=R.uniform(.45,1.25); st2.box((s_*(x+w/2),-33.35+R.uniform(-.04,.04),z+h_/2+R.uniform(-.02,.02)),(w-.03,.7,h_+R.uniform(-.03,.01)),bev=.08); x+=w
        z+=h_
for i in range(6):
    x=-7.2
    while x<7.19: w=min(R.uniform(1.3,2.2),7.2-x); w=7.2-x if 7.2-x-w<.5 else w; st2.box((x+w/2,-33.2-.15-(5-i)*.30,.1*(i+1)),(w-.012,.62,.2*(i+1)-.004),bev=.025); x+=w
for a_ in(0,): st.box((0,-32.4,H1-.05),(66.,1.9,.12),bev=.01)
# 十九社
for s_,x in((-1,-45.),(1,44.)):
    st2.box((x,-43.5,.35),(6.,33.5,.7),bev=.05); at_(0,0,.6)
    for i in range(15): y=-60+i*33/14*1.; az.box((x-s_*2.1,y+.0,1.6),(.24,.24,3.2)); az.box((x+s_*1.6,y,1.6),(.2,.2,3.2))
    for z in(.5,1.3,3.0): ay.box((x-s_*2.1,-43.5,z),(.16,33,.2))
    for i in range(110): az.box((x-s_*.9,-60+(i+.5)*.3,1.8),(.08,.285,2.6),bev=.008)
    gable(x,-43.5,5.4,3.1,3.3,17.4,'y',.4,.3,.2,14,40); cop.box((x,-43.5,5.55),(.5,35,.32)); at_()
exec(open('haiden.py').read())
at_()
# ---- 地面: 砂利、敷石、赤い丸 ----
PIL=((0,-43.),(0,-36.9),(7.3,-43.)); LR=.675                        # 宇豆柱、心御柱、南東の柱。丸太1本の太さ1.35m
LOG=[(PX+.78*math.cos(math.radians(90+120*k)),PY+.78*math.sin(math.radians(90+120*k))) for PX,PY in PIL for k in range(3)]
PX0,PX1,PY0,PY1=-12.,12.,-52.,-33.4
y=PY0; row=0
while y<PY1-.02:
    h_=min(R.choice((.62,.74,.86)),PY1-y); 
    if PY1-y-h_<.3: h_=PY1-y
    x=PX0-R.uniform(0,.5)
    while x<PX1:
        w=R.uniform(.95,1.75); x2=min(x+w,PX1); x2=PX1 if PX1-x2<.4 else x2
        a=max(x,PX0); st.box(((a+x2)/2,y+h_/2,-.06+R.uniform(-.004,.004)),(x2-a-.014,h_-.014,.2),rx=R.uniform(-.002,.002),ry=R.uniform(-.002,.002),bev=.012); x=x2
    y+=h_
def pave(x0,x1,y0,y1,sk=lambda y:0.,rw=.92):
    y=y0
    while y<y1-.02:
        h_=min(rw,y1-y); x=x0
        while x<x1-.02: w=min(R.uniform(1.1,1.7),x1-x); w=x1-x if x1-x-w<.5 else w; st.box((x+w/2+sk(y+h_/2),y+h_/2,-.07+R.uniform(-.004,.004)),(w-.014,h_-.014,.2),bev=.012); x+=w
        y+=h_
pave(5.6,10.4,-140,-97.); pave(5.6,10.4,-97.,-82.1,lambda y:-3.6*min(1,max(0,(y+97.)/13.))); pave(-14.,16.,-82.,-78.9); pave(10.7,16.,-78.9,-52.1)   # 銅の鳥居から拝殿へ
for a in(PX0-.17,PX1+.17): st2.box((a,(PY0+PY1)/2,-.03),(.3,PY1-PY0+.6,.24))
for i,(x,yy) in enumerate(LOG): red.log((x,yy,-.1),(x,yy,.047),LR,LR,72,1,0)
for b_ in(ax,ay,az,cop,gold,st,st2,red,grn,brz,gld,dz_,dx_,dy_,whi,grt,crv,blk,brc): b_.done()
rf.done(); rc.done(); rk.done(); sw.done('しめ縄')
def gravel():
    m=bpy.data.materials.new('砂利'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.8; tc=n.new('ShaderNodeTexCoord'); v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=26; l.new(tc.outputs['Object'],v.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=lin('#6C675D'); e[1].color=lin('#B9B2A2'); se=n.new('ShaderNodeSeparateColor'); l.new(v.outputs['Color'],se.inputs[0]); l.new(se.outputs[0],r.inputs[0]); dk=n.new('ShaderNodeMix'); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; dk.inputs['Factor'].default_value=1.; mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.0; mr.inputs['From Max'].default_value=.62; mr.inputs['To Min'].default_value=1.1; mr.inputs['To Max'].default_value=.35; l.new(v.outputs['Distance'],mr.inputs['Value']); l.new(r.outputs[0],dk.inputs['A']); l.new(mr.outputs[0],dk.inputs['B']); l.new(dk.outputs['Result'],b.inputs['Base Color']); bp=n.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.03; l.new(v.outputs['Distance'],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return fogged(m)
def gz(x,y):
    q=max(0,(y-55)/200); z=92*min(1,q)**1.25*(.6+.55*MN.noise(V((x*.006+3,y*.005,1)))+.2*MN.noise(V((x*.02,y*.02,5)))); q=max(0,(abs(x)-75)/220); return max(z,0)+55*min(1,q)**1.4*(.6+.5*MN.noise(V((x*.006,y*.006,9))))-.03
def sheet_(xs,ys,mat,fn):
    m=len(ys); v=[(x,y,fn(x,y)) for x in xs for y in ys]; f=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(len(xs)-1) for j in range(m-1)]; me=bpy.data.meshes.new('地'); me.from_pydata(v,[],f); me.materials.append(mat); me.polygons.foreach_set('use_smooth',[True]*len(f)); S.collection.objects.link(bpy.data.objects.new('地',me))
GV=gravel(); sheet_(np.linspace(-33.2,33.2,30),np.linspace(-33.,30.2,30),GV,lambda x,y:H1-.03); sheet_(np.linspace(-60,60,40),np.linspace(-372,-300,30),GV,lambda x,y:-.012)
sheet_(np.linspace(-46,46,60),np.linspace(-150,50,100),GV,lambda x,y:-.012-.012*abs(MN.noise(V((x*.4,y*.4,0)))))
sheet_(np.linspace(-600,600,130),np.linspace(-500,800,140),GR,lambda x,y:gz(x,y)-(.12 if abs(x)<50 else 0))
# ---- 木 ----
hi=[cedar(k,h,9000,120,40) for k,h in enumerate((21,24,19))]; lo=[cedar(10+k,h,900,44,16) for k,h in enumerate((21,24,18,22))]
def pine(k,H):
    """松: 曲がった幹と、平たい葉のかたまり"""
    r=np.random.default_rng(50+k); v=[];f=[];q=[];mi=[]; path=[V((0,0,-.3))]; d=V((r.normal(0,.15),r.normal(0,.15),1))
    for i in range(9): d=(d+V((r.normal(0,.22),r.normal(0,.22),.25))).normalized(); path.append(path[-1]+d*H/9)
    def tube(ps,r0,r1,n=9):
        o=len(v)
        for j,p in enumerate(ps):
            rr=r0+(r1-r0)*j/(len(ps)-1)
            for i in range(n): a=i/n*math.tau; v.append((p.x+rr*math.cos(a),p.y+rr*math.sin(a),p.z)); q.append(.5)
        for j in range(len(ps)-1):
            for i in range(n): f.append((o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i)); mi.append(0)
    tube(path,H*.026,H*.008)
    def tuft(c,R0):
        n=int(1500*R0**2/4)
        for _ in range(n):
            a=r.random()*math.tau; u=math.sqrt(r.random()); z=r.random(); p=np.array([c.x+R0*u*math.cos(a),c.y+R0*u*math.sin(a),c.z+R0*.36*(1-u*u)**.5*(z*1.3-.3)]); ax_=np.array([r.normal(0,.6),r.normal(0,.6),r.uniform(.2,1)]); ax_=ax_/np.linalg.norm(ax_)*r.uniform(.16,.34); e=np.cross(ax_,r.normal(0,1,3)); e=e/np.linalg.norm(e)*.035; o=len(v); v.extend([tuple(p-e),tuple(p+e),tuple(p+ax_)]); c_=float(np.clip(.15+.6*z+r.normal(0,.12),0,1)); q.extend([c_*.7,c_*.7,c_]); f.append((o,o+1,o+2)); mi.append(1)
    for i in range(3,10):
        for _ in range(3 if i<9 else 1):
            a=r.random()*math.tau; ln=H*.30*(1-.06*(i-3))*r.uniform(.5,1.) if i<9 else .3; b=path[i]+V((math.cos(a)*ln,math.sin(a)*ln,ln*r.uniform(-.05,.3))); m_=(path[i]+b)/2+V((0,0,ln*.1)); tube([path[i],m_,b],H*.009,H*.003,5); tuft(b,H*r.uniform(.10,.15)); tuft(m_+V((r.normal(0,.6),r.normal(0,.6),.3)),H*.085)
    me=bpy.data.meshes.new(f'松{k}'); me.from_pydata([tuple(x) for x in v],[],f); at=me.attributes.new('rnd','FLOAT','POINT'); at.data.foreach_set('value',q); me.materials.append(BARK); me.materials.append(LF); me.polygons.foreach_set('material_index',mi); me.update(); return me
pn=[pine(k,h) for k,h in enumerate((13,15,11))]
def put(x,y,ms,s):
    if x>10 and any(abs((x-qx)*math.sin(math.radians(20))+(y-qy)*math.cos(math.radians(20)))<w for qx,qy,w in((0,-43,8.),(3,-40,8.),(0,3,7.),(4,-76,8.))): return   # 赤い丸と本殿に朝日を通す
    if 38<abs(x)<51 and -63<y<-24: return
    if x<0 and y>-80 and x>-20 and ms is hi: return
    if (x<0 and x>-66 and y<-26 and y>-150 and ms is hi) or (x<0 and y>-80 and ms is pn): return
    o=bpy.data.objects.new('t',R.choice(ms)); o.location=(x,y,gz(x,y)-.2); k=s*R.uniform(.85,1.15); o.scale=(k,k,k*R.uniform(.92,1.1)); o.rotation_euler=(R.gauss(0,.02),R.gauss(0,.02),R.random()*6.28); S.collection.objects.link(o)
for s_ in(-1,1):
    for i in range(9): put(s_*R.uniform(13,17),-122+i*8+R.uniform(-2,2),pn,R.uniform(.8,1.))
for _ in range(330): x=R.choice((-1,1))*R.uniform(40,95); y=R.uniform(-140,60); put(x,y,hi,.95)
for _ in range(3300):
    x,y=R.uniform(-420,420),R.uniform(44,420)
    put(x,y,hi if y<75 and abs(x)<80 else lo,1.)
for _ in range(420):                                                # 神楽殿の裏山
    x,y=R.uniform(-130,130),R.uniform(-296,-225); o=bpy.data.objects.new('t',R.choice(lo+hi)); o.location=(x,y,(y+296)*.42-.3); k=R.uniform(.75,1.05); o.scale=(k,k,k); o.rotation_euler=(0,0,R.random()*6.28); S.collection.objects.link(o)
for x,y,k in((-21,-331,.8),(-25,-340,.7),(-30,-326,.9),(23,-322,.8),(29,-318,.9)): o=bpy.data.objects.new('t',R.choice(pn)); o.location=(x,y,-.2); o.scale=(k,k,k); S.collection.objects.link(o)
sheet_(np.linspace(-170,170,24),np.linspace(-297,-215,12),GR,lambda x,y:(y+297)*.42-.2)
print('境内')
