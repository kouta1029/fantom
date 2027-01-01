"""いまの境内のために足した道具: 位置ずらし、銅の屋根、金具、藁のしめ縄。keidai.py から exec される"""
OFF=[V((0,0,0))]
_ba=B.add
def _add(s,v,f,r=None,sm=False): _ba(s,[V(p)+OFF[0] for p in v],f,r,sm)
B.add=_add
def at_(x=0,y=0,z=0): OFF[0]=V((x,y,z))
def nodes(m): return m.node_tree.nodes,m.node_tree.links
def copper(name,c1,c2,streak=1.):
    """銅板葺: 流れに沿った緑青のすじと、横の継ぎ目"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=nodes(m); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.5; b.inputs['Metallic'].default_value=.25; uv=n.new('ShaderNodeAttribute'); uv.attribute_name='sl'
    def noi(sc,d): mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; l.new(uv.outputs['Vector'],mp.inputs['Vector']); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.; t.inputs['Detail'].default_value=d; l.new(mp.outputs[0],t.inputs['Vector']); return t
    t=noi((2.6,.25,1),5); br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1.; br.inputs['Brick Width'].default_value=.9; br.inputs['Row Height'].default_value=.28; br.inputs['Mortar Size'].default_value=.012; br.inputs['Color1'].default_value=(1,1,1,1); br.inputs['Color2'].default_value=(.80,.80,.80,1); br.inputs['Mortar'].default_value=(.35,.35,.35,1); l.new(uv.outputs['Vector'],br.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.34; e[1].position=.66; e[0].color=lin(c1); e[1].color=lin(c2); l.new(t.outputs[0],r.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.8; l.new(r.outputs[0],mx.inputs['A']); l.new(br.outputs['Color'],mx.inputs['B']); l.new(mx.outputs['Result'],b.inputs['Base Color']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.02; l.new(br.outputs['Color'],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return fogged(m)
def straw():
    m=bpy.data.materials.new('藁'); m.use_nodes=True; n,l=nodes(m); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.8; uv=n.new('ShaderNodeAttribute'); uv.attribute_name='sl'
    def noi(sc,d,di=0.): mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; l.new(uv.outputs['Vector'],mp.inputs['Vector']); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.; t.inputs['Detail'].default_value=d; t.inputs['Distortion'].default_value=di; l.new(mp.outputs[0],t.inputs['Vector']); return t
    t=noi((48.,2.2,1),4,.3); t2=noi((1.6,1.3,1),4); se=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs['Vector'],se.inputs[0])
    w=n.new('ShaderNodeMath'); w.operation='SINE'; q=n.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=math.tau/.21; l.new(se.outputs['Y'],q.inputs[0]); l.new(q.outputs[0],w.inputs[0]); th=n.new('ShaderNodeMapRange'); th.inputs['From Min'].default_value=.86; th.inputs['From Max'].default_value=1.; l.new(w.outputs[0],th.inputs['Value'])   # 締めた細縄の跡
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.28; e[1].position=.70; e[0].color=lin('#6E5630'); e[1].color=lin('#E2C88E'); l.new(t.outputs[0],r.inputs[0]); hv=n.new('ShaderNodeHueSaturation'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.72; mr.inputs['To Max'].default_value=1.15; l.new(t2.outputs[0],mr.inputs['Value']); d_=n.new('ShaderNodeMath'); d_.operation='MULTIPLY_ADD'; d_.inputs[1].default_value=-.30; l.new(th.outputs[0],d_.inputs[0]); l.new(mr.outputs[0],d_.inputs[2]); l.new(d_.outputs[0],hv.inputs['Value']); l.new(r.outputs[0],hv.inputs['Color']); l.new(hv.outputs[0],b.inputs['Base Color'])
    h=n.new('ShaderNodeMath'); h.operation='MULTIPLY_ADD'; h.inputs[1].default_value=-.8; l.new(th.outputs[0],h.inputs[0]); l.new(t.outputs[0],h.inputs[2]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.03; l.new(h.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return fogged(m)
CPR=copper('銅板葺','#545E59','#84918A'); CPK=copper('神楽殿の屋根','#4A5753','#75837D'); STR=straw()
GRN=flat('緑青','#3E5450',.6,.25,2.5,.3,'#5E7974'); BRZ=flat('青銅','#232B28',.45,.55,2.,.3,'#3E5049'); GLD=flat('金の飾り','#8C6A22',.38,.85,14,1.,'#D9B455'); DKW=wood('濃い木','#241A14','#54402F',2,.6,.8); DKX=wood('濃い木x','#2A2019','#5E4A38',0,.6); DKY=wood('濃い木y','#2A2019','#5E4A38',1,.6); WHI=flat('白','#E9E6DC',.8); GRT=flat('黒い御影石','#15171A',.22,.0,9,.05,'#25282B'); CRV=flat('彫刻','#5C5042',.8,0,7,1.6,'#B3A48A'); BLKC=flat('黒い銅','#1A1C1D',.45,.45,3,.25,'#2C302F'); BRC=flat('破風','#292422',.6,.1,4,.2,'#40352F')
grn,brz,gld,dz_,dx_,dy_,whi,grt,crv,blk,brc=B('grn',GRN),B('brz',BRZ),B('gld',GLD),B('dz',DKW),B('dx',DKX),B('dy',DKY),B('whi',WHI),B('grt',GRT),B('crv',CRV),B('blk',BLKC),B('brc',BRC)
class Skin:
    """流れの向き(sl)を持つ、なめらかな面"""
    def __init__(s,mat): s.v=[];s.u=[];s.f=[];s.m=mat
    def grid(s,P,U,close=False):
        o=len(s.v); a,b=len(P),len(P[0])
        for p,u in zip(P,U): s.v+=[tuple(V(q)+OFF[0]) for q in p]; s.u+=[(x[0],x[1],0) for x in u]
        for i in range(a-1):
            for j in range(b-1): s.f.append((o+i*b+j,o+i*b+j+1,o+(i+1)*b+j+1,o+(i+1)*b+j))
    def done(s,name):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); a=me.attributes.new('sl','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(s.u,np.float32).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(s.f)); me.materials.append(s.m); me.update(); S.collection.objects.link(bpy.data.objects.new(name,me))
sw=Skin(STR)
def tube(path,rad,n=28,cap=True,seed=0):
    path=[V(p) for p in path]; P=[];U=[]; s_=0; up=V((0,0,1)); r_=np.random.default_rng(seed); ph=r_.uniform(0,6.28,6); m=len(path)
    for i,p in enumerate(path):
        t=(path[min(i+1,m-1)]-path[max(i-1,0)]).normalized(); x=t.cross(up); x=(x if x.length>.05 else V((0,1,0))).normalized(); y=x.cross(t); s_+=(p-path[i-1]).length if i else 0; r=rad[i] if hasattr(rad,'__len__') else rad
        P.append([p+(x*math.cos(a)+y*math.sin(a))*r*(1+.012*math.sin(5*a+ph[0]+s_*2)+.008*math.sin(9*a+ph[1]-s_*3)) for a in np.linspace(0,math.tau,n+1)]); U.append([(a*r+seed*3.1,s_) for a in np.linspace(0,math.tau,n+1)])
    if cap:
        for e,k in((0,-1),(-1,1)):
            c=path[e]; rs=[1,.72,.36,.02]; t=(path[1]-path[0] if e==0 else path[-1]-path[-2]).normalized(); r=rad[e] if hasattr(rad,'__len__') else rad
            Q=[[c+(q-c)*f+t*k*r*.22*(1-f*f) for q in P[e]] for f in rs]; sw.grid(Q,[[(u[0]*f,u[1]+f*r) for u in U[e]] for f in rs])
    sw.grid(P,U)
def shimenawa(c,Ln,R_,turns,zlog,sag,tass,cords,th):
    """左が太く始まり、右へ細くなる、2本撚りの大しめ縄。前から見て、縄目は左上から右下へ流れる"""
    c=V(c); N=int(turns*56); pr=lambda t:float(np.interp(t,(0,.07,.22,.45,.66,.85,1.),(.66,.80,.98,1.,.88,.62,.34))); zz=lambda t:c.z+sag*((2*t-1)**2)*(1.25 if t>.5 else .9)-sag*.35
    for k in(0,1):
        P=[];Q=[]
        for i in range(N+1): t=i/N; r=R_*pr(t); a=2*math.pi*turns*t+k*math.pi+.5; P.append((c.x-Ln/2+Ln*t,c.y-r*.47*math.sin(a),zz(t)+r*.47*math.cos(a))); Q.append(r*.565)
        tube(P,Q,36,True,k+1)
    # 右の端: 細い縄尻
    e=V((c.x+Ln/2-.02*Ln,c.y,zz(1.))); tube([e,e+V((.03*Ln,-.02,.012*Ln)),e+V((.055*Ln,-.03,.035*Ln))],[R_*.30,R_*.22,R_*.10],16,True,7)
    # 〆の子
    H_,W_=th
    for t in tass:
        r=R_*pr(t); x=c.x-Ln/2+Ln*t; zt=zz(t)-r*.55; zb=zz(t)-r-H_*.72; ang=np.linspace(0,math.tau,49); P=[];U=[]
        for i in range(17): u=i/16; rr=W_*(.30+.70*u**.75); P.append([(x+rr*math.cos(a)*(1+.012*math.sin(17*a)*u),c.y+rr*math.sin(a)*(1+.012*math.sin(17*a)*u),zt+(zb-zt)*u) for a in ang]); U.append([(a*W_*.8,u*(zt-zb)*.55) for a in ang])
        for f in(.9,.55,.02): P.append([(x+W_*f*math.cos(a),c.y+W_*f*math.sin(a),zb+.05*(1-f)) for a in ang]); U.append([(a*W_*f,f*7) for a in ang])
        sw.grid(P,U)
        for u in(.42,): zc=zt+(zb-zt)*u; rr=W_*(.30+.70*u**.75)*1.03; tube([(x+rr*math.cos(a),c.y+rr*math.sin(a),zc) for a in np.linspace(0,math.tau,33)],R_*.035,8,False,9)
    # 吊り縄
    for t in cords:
        r=R_*pr(t)*1.10; x=c.x-Ln/2+Ln*t; zc=zz(t); rl=.22 if zlog-zc>1. else .13; Pt=[(x,c.y-rl,zlog)]+[(x+.05*Ln/13*math.sin(a),c.y-r*math.cos(a),zc+r*math.sin(a)) for a in np.linspace(.9,-1.57,14)]+[(x,c.y+r*math.cos(a),zc+r*math.sin(a)) for a in np.linspace(-1.5,.9,12)]+[(x,c.y+rl,zlog),(x,c.y,zlog+rl),(x,c.y-rl,zlog)]
        D=[V(Pt[0])]
        for p,q in zip(Pt[:-1],Pt[1:]):
            m=max(1,int((V(q)-V(p)).length/(R_*.06))); D+=[V(p)+(V(q)-V(p))*(i+1)/m for i in range(m)]
        w=R_*.046
        for k in(0,1): tube([p+V((math.cos(i*.42+k*math.pi)*w,0,math.sin(i*.42+k*math.pi)*w*.3)) for i,p in enumerate(D)],w,7,False,11+k)
    for a_,b_ in zip(tass[:-1],tass[1:]):   # 白い紙垂
        t=(a_+b_)/2; x=c.x-Ln/2+Ln*t; z=zz(t)-R_*pr(t)-R_*.10; w=R_*.13
        for i in range(3): whi.box((x+(-1)**i*w*.45,c.y-R_*.2,z-i*w*1.25-w*.6),(w*1.15,.015,w*1.35),ry=.12*(-1)**i,bev=.002)
def hexa(b,c,r,th=.06):
    """正面(南)を向いた六角の紋"""
    c=V(c); v=[c+V((r*math.cos(a),y,r*math.sin(a))) for y in(-th,0) for a in np.linspace(0,math.tau,7)[:-1]+math.pi/2]; b.add(v,[tuple(range(6)),tuple(range(11,5,-1))]+[(i,i+6,(i+1)%6+6,(i+1)%6) for i in range(6)])
def barge(cx,y,h,ex,lift,b1,w,gold=(),nseg=14,th=.16,up=.30,b2=None):
    """破風板と金の飾り。h(u):屋根の線"""
    f=lambda u:h(u)+lift*(.35+.65*u)-up
    for sg in(-1,1):
        P=[V((cx+sg*ex*u,y,f(u))) for u in np.linspace(0,1,nseg)]
        for p,q in zip(P[:-1],P[1:]):
            d_=q-p; a=-math.atan2(d_.z,d_.x); b1.box((p+q)/2,(d_.length+.05,th,w),ry=a,bev=.02)
            if b2: b2.box((p+q)/2+V((0,-th*.4,w*.42)),(d_.length+.05,th,w*.22),ry=a,bev=.01)
        for u0,u1,k in gold:
            m=max(1,int((u1-u0)*ex/.35)); 
            for i in range(m): p=V((cx+sg*ex*(u0+(u1-u0)*i/m),y,f(u0+(u1-u0)*i/m))); q=V((cx+sg*ex*(u0+(u1-u0)*(i+1)/m),y,f(u0+(u1-u0)*(i+1)/m))); d_=q-p; e=1-.45*abs(2*(i+.5)/m-1)**2; gld.box((p+q)/2+V((0,-th*.52,-w*.06)),(d_.length+.03,.03,w*.62*k*e),ry=-math.atan2(d_.z,d_.x),bev=.008)
def onigawara(cx,y,z,s,b=None):
    """棟の端の飾り"""
    b=b or blk; b.box((cx,y,z+.42*s),(.85*s,.32,.95*s),bev=.08); b.box((cx,y,z+.95*s),(1.05*s,.36,.18*s),bev=.05); hexa(gld,(cx,y-.16,z+.45*s),.20*s,.04)
    for sg in(-1,1):
        for i,(dx,dz,r) in enumerate(((.62,.12,.20),(.92,-.12,.17),(1.2,-.34,.14),(1.44,-.52,.11))):
            P=[V((cx+sg*(dx*s+r*s*math.cos(a)*(1-a/11)),y,z+(dz+.10)*s+r*s*math.sin(a)*(1-a/11))) for a in np.linspace(0,5.6,12)]
            for p,q in zip(P[:-1],P[1:]): b.log(p,q,.11*s,.11*s,8,1,0)
def lantern(x,y,z,s=1.):
    """白い提灯"""
    P=[(0,.10),(.06,.20),(.2,.27),(.5,.29),(.8,.27),(.94,.20),(1.,.10)]; n=20; v=[(x+r*s*math.cos(a),y+r*s*math.sin(a),z-h*.85*s) for h,r in P for a in np.linspace(0,math.tau,n+1)[:-1]]; whi.add(v,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(P)-1) for j in range(n)],.5,True); [blk.log((x,y,z+a),(x,y,z+b_),.12*s,.12*s,14,1,0) for a,b_ in((-.02,.06),(-.93*s,-.84*s))]; hexa(blk,(x,y-.285*s,z-.42*s),.15*s,.02)
