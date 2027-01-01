"""2章の発掘の穴。原点=宇豆柱(正面)の束の中心、+y=北、z=0が今の地面。 束の中心3か所と穴の形、柱、石、水"""
from base import *
import cv2
bpy.data.objects['日'].rotation_euler=(0,0,0)
LR=.675; OFF=.78; BUN=[(0.,0.),(0.,6.1),(7.3,0.)]      # 正面(宇豆柱)、真ん中(心御柱)、南東の角。1章の赤い丸と同じ間隔
FLO=-1.20; DEEP=-1.60; TOPZ=-1.325
def logs(b,rot=90): return [(BUN[b][0]+OFF*math.cos(math.radians(rot+120*k)),BUN[b][1]+OFF*math.sin(math.radians(rot+120*k))) for k in range(3)]
# ---- 雑音 ----
_g={}
def vn(x,y,s,o=4,seed=0,p=.5):
    """値の雑音。s:いちばん粗い波の長さ(m)。およそ-1〜1"""
    r=0;a=1;t=0
    for i in range(o):
        if (seed,i) not in _g: _g[seed,i]=np.random.default_rng(seed*97+i).uniform(-1,1,(256,256)).astype(np.float32)
        G_=_g[seed,i]; u=np.asarray(x)/s*2**i+i*17.3+90; v=np.asarray(y)/s*2**i+i*9.1+90; iu=np.floor(u).astype(int); iv=np.floor(v).astype(int); fu=u-iu; fv=v-iv; fu=fu*fu*(3-2*fu); fv=fv*fv*(3-2*fv); q=lambda a_,b_:G_[a_%256,b_%256]
        r=r+a*((q(iu,iv)*(1-fu)+q(iu+1,iv)*fu)*(1-fv)+(q(iu,iv+1)*(1-fu)+q(iu+1,iv+1)*fu)*fv); t+=a; a*=p
    return r/t*1.7
sm=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-e0)/(e1-e0),0,1))
RECT=[(-4.0,4.0,-3.9,10.0),(3.,11.2,-3.9,3.9)]
def inside(x,y):
    """穴の縁からの距離(内側が正)"""
    d=np.full(np.shape(x),-99.)
    for x0,x1,y0,y1 in RECT:
        ax,ay=np.minimum(x-x0,x1-x),np.minimum(y-y0,y1-y); q=np.where((ax>0)&(ay>0),np.minimum(ax,ay),-np.hypot(np.minimum(ax,0),np.minimum(ay,0))); d=np.maximum(d,q)
    return d
def terrain(x,y):
    d=inside(x,y)+.05*vn(x,y,.9,4,1); w=1+.12*vn(x,y,.35,3,2)
    a=sm(0,.20,d)*.62; b=sm(.62,.62+.20*w,d)*(-FLO-.62); z=-(a+b)+.022*vn(x,y,.5,5,3)*sm(-.3,0,d)+.030*vn(x,y,1.7,3,4)*sm(.8,1.2,d)+.012*vn(x,y,.10,3,5)*sm(-.05,.05,d)
    dr=np.exp(-((d-1.10)/.13)**2)*sm(.85,1.0,d); return z-.13*dr       # 壁ぎわの、水を抜く細い溝
def logtop(k,x,y,b=0):
    """k本目の丸太の、すり減った頭の高さ。x,y:束の中心から"""
    cx,cy=np.array(logs(b)[k])-BUN[b]; dx,dy=x-cx,y-cy; r=np.hypot(dx,dy); s=20+k+3*b
    z=TOPZ+.055*vn(x,y,.55,3,s)+.022*vn(x,y,.11,4,s+9)+.0028*np.sin(r*95+4*vn(x,y,.4,2,s+3))*sm(.05,.2,r)+.05*(1-(r/LR)**2)-.10*sm(.80,1.0,r/LR+.10*vn(x,y,.25,2,s+4)); a=np.arctan2(dy,dx)
    q=np.random.default_rng(300+s)
    for i in range(13):   # 干割れ
        aa=q.uniform(0,6.28); big=i<2; wd=q.uniform(.012,.020) if big else q.uniform(.004,.008); dp=q.uniform(.07,.11) if big else q.uniform(.02,.05); r0=q.uniform(.03,.12) if big else q.uniform(.12,.45); r1=.75 if big else r0+q.uniform(.12,.35)
        da=np.angle(np.exp(1j*(a-aa-.16*vn(r,r*0,.22,3,s*7+i)))); z=z-dp*np.exp(-(da*r/(wd*(.5+r)))**2)*sm(r0,r0+.1,r)*(1-sm(r1-.08,r1,r))
    return z
def grid(xs,ys):
    X,Y=np.meshgrid(xs,ys,indexing='ij'); n,m=X.shape; i=np.arange((n-1)*m).reshape(n-1,m)[:,:-1].ravel(); return X.ravel(),Y.ravel(),np.c_[i,i+m,i+m+1,i+1]
def mesh(name,v,f,mat,rnd=None,smooth=True):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); k=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.polygons.foreach_set('use_smooth',[smooth]*len(f))
    if rnd is not None: a=me.attributes.new('rnd','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(rnd,np.float32))
    me.materials.append(mat); me.update(calc_edges=True); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
def setz(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
# ---- 質感 ----
def nd(n,t,**k):
    x=n.new(t)
    for a,b in k.items(): x.inputs[a.replace('_',' ')].default_value=b
    return x
def soilmat():
    m=bpy.data.materials.new('土'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; ge=n.new('ShaderNodeNewGeometry'); P=ge.outputs['Position']; se=n.new('ShaderNodeSeparateXYZ'); l.new(P,se.inputs[0])
    nz=nd(n,'ShaderNodeTexNoise',Scale=.9,Detail=5); l.new(P,nz.inputs['Vector']); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.26; l.new(nz.outputs[0],ma.inputs[0]); l.new(se.outputs['Z'],ma.inputs[2])
    mr=nd(n,'ShaderNodeMapRange',From_Min=-1.5,From_Max=.13); l.new(ma.outputs[0],mr.inputs['Value']); cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; cols=((0,'#2A221C'),(.17,'#46372A'),(.27,'#544334'),(.33,'#2A221B'),(.42,'#64564A'),(.50,'#3A2D22'),(.62,'#74685A'),(.70,'#46382A'),(.80,'#83786A'),(.90,'#5C4D3C'),(1,'#8F8677'))
    e[0].color=lin(cols[0][1]); e[1].color=lin(cols[-1][1])
    for p,q in cols[1:-1]: x=e.new(p); x.color=lin(q)
    l.new(mr.outputs[0],cr.inputs[0]); n2=nd(n,'ShaderNodeTexNoise',Scale=26,Detail=9,Roughness=.72); l.new(P,n2.inputs['Vector']); n3=nd(n,'ShaderNodeTexNoise',Scale=2.3,Detail=4); l.new(P,n3.inputs['Vector'])
    def mul(a,src,lo,hi,f0=.3,f1=.7):
        q=nd(n,'ShaderNodeMapRange',From_Min=f0,From_Max=f1,To_Min=lo,To_Max=hi); l.new(src,q.inputs['Value']); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=1; l.new(a,x.inputs['A']); l.new(q.outputs[0],x.inputs['B']); return x.outputs['Result']
    c=mul(mul(cr.outputs[0],n2.outputs[0],.5,1.45),n3.outputs[0],.6,1.25); l.new(c,b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value=.4
    w=nd(n,'ShaderNodeMapRange',From_Min=.42,From_Max=.60,To_Min=.30,To_Max=.85); l.new(n3.outputs[0],w.inputs['Value']); z2=nd(n,'ShaderNodeMapRange',From_Min=-1.25,From_Max=-.75); l.new(se.outputs['Z'],z2.inputs['Value']); x=n.new('ShaderNodeMath'); x.operation='MAXIMUM'; l.new(w.outputs[0],x.inputs[0]); l.new(z2.outputs[0],x.inputs[1]); l.new(x.outputs[0],b.inputs['Roughness'])
    bp=nd(n,'ShaderNodeBump',Strength=.75,Distance=.014); l.new(n2.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
SOILM=soilmat()
def oldwood(name='柱の木',side=False,fresh=False):
    """水を含んだ杉。頭は年輪、横は縦の木目。各丸太の中心を原点に置く"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); P=tc.outputs['Object']; oi=n.new('ShaderNodeObjectInfo')
    if side:
        mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(15,15,.55); l.new(P,mp.inputs['Vector']); t=nd(n,'ShaderNodeTexNoise',Scale=1.,Detail=6,Roughness=.68,Distortion=.35); l.new(mp.outputs[0],t.inputs['Vector'])
    else:
        wn=nd(n,'ShaderNodeTexNoise',Scale=2.2,Detail=3); l.new(P,wn.inputs['Vector']); se=n.new('ShaderNodeSeparateXYZ'); l.new(P,se.inputs[0]); cb=n.new('ShaderNodeCombineXYZ'); l.new(se.outputs[0],cb.inputs[0]); l.new(se.outputs[1],cb.inputs[1]); le=n.new('ShaderNodeVectorMath'); le.operation='LENGTH'; l.new(cb.outputs[0],le.inputs[0]); ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.10; l.new(wn.outputs[0],ad.inputs[0]); l.new(le.outputs['Value'],ad.inputs[2])
        c2=n.new('ShaderNodeCombineXYZ'); l.new(ad.outputs[0],c2.inputs[0]); l.new(oi.outputs['Random'],c2.inputs[1]); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(46,9,1); l.new(c2.outputs[0],mp.inputs['Vector']); t=nd(n,'ShaderNodeTexNoise',Scale=1.,Detail=5,Roughness=.7); l.new(mp.outputs[0],t.inputs['Vector'])
    f=nd(n,'ShaderNodeTexNoise',Scale=34,Detail=7,Roughness=.72); l.new(P,f.inputs['Vector']); bl=nd(n,'ShaderNodeTexNoise',Scale=2.6,Detail=5,Roughness=.6); l.new(P,bl.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; cs=('#150C07','#3B2215','#6E4A30') if not fresh else ('#3A261A','#72503A','#A58768'); e[0].position=.28; e[0].color=lin(cs[0]); e[1].position=.74; e[1].color=lin(cs[2]); x=e.new(.5); x.color=lin(cs[1]); l.new(t.outputs[0],r.inputs[0])
    def mul(a,src,lo,hi,f0=.3,f1=.7):
        q=nd(n,'ShaderNodeMapRange',From_Min=f0,From_Max=f1,To_Min=lo,To_Max=hi); l.new(src,q.inputs['Value']); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=1; l.new(a,x.inputs['A']); l.new(q.outputs[0],x.inputs['B']); return x.outputs['Result']
    wc=mul(mul(r.outputs[0],f.outputs[0],.45,1.45),bl.outputs[0],.5,1.35)
    if not side and not fresh:      # くぼみに残る土
        gr=nd(n,'ShaderNodeTexNoise',Scale=5.5,Detail=8,Roughness=.7); l.new(P,gr.inputs['Vector']); gm=nd(n,'ShaderNodeMapRange',From_Min=.52,From_Max=.66,To_Max=.8); l.new(gr.outputs[0],gm.inputs['Value']); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(gm.outputs[0],x.inputs['Factor']); l.new(wc,x.inputs['A']); x.inputs['B'].default_value=lin('#3D2C1F'); wc=x.outputs['Result']
    l.new(wc,b.inputs['Base Color']); q=nd(n,'ShaderNodeMapRange',From_Min=.38,From_Max=.62,To_Min=.22 if not fresh else .5,To_Max=.60 if not fresh else .75); l.new(bl.outputs[0],q.inputs['Value']); l.new(q.outputs[0],b.inputs['Roughness'])
    a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.55; l.new(f.outputs[0],a.inputs[0]); l.new(t.outputs[0],a.inputs[2]); bp=nd(n,'ShaderNodeBump',Strength=.7,Distance=.016); l.new(a.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
WT=oldwood(); WS=oldwood('柱の横',True)
def stonemat():
    m=bpy.data.materials.new('詰め石'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; ge=n.new('ShaderNodeNewGeometry'); at=n.new('ShaderNodeAttribute'); at.attribute_name='rnd'; t=nd(n,'ShaderNodeTexNoise',Scale=14,Detail=8,Roughness=.7); l.new(ge.outputs['Position'],t.inputs['Vector']); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.7; l.new(at.outputs['Fac'],ma.inputs[0]); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=.6; l.new(t.outputs[0],mm.inputs[0]); l.new(mm.outputs[0],ma.inputs[2])
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.2; e[0].color=lin('#231E18'); e[1].position=.95; e[1].color=lin('#5C5345'); x=e.new(.55); x.color=lin('#3D362B'); l.new(ma.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.66; bp=nd(n,'ShaderNodeBump',Strength=.5,Distance=.01); l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
STM=stonemat()
# ---- 地面 ----
def axis(a,b,s,far):
    m=np.arange(a,b+s/2,s); o=[];q=s;p=0
    while p<far: q*=1.35; p+=q; o.append(p)
    return np.r_[a-np.array(o[::-1]),m,b+np.array(o)]
PH=2.62
class Ground:
    def __init__(s):
        s.X,s.Y,f=grid(axis(-4.6,11.8,.034,30),axis(-4.5,10.6,.034,30)); z=terrain(s.X,s.Y); s.z0=z.copy()
        for bx,by in BUN: z=np.where((np.abs(s.X-bx)<PH-.16)&(np.abs(s.Y-by)<PH-.16),z-.55,z)
        s.o=mesh('地面',np.c_[s.X,s.Y,z],f,SOILM); NG=[540,330,330]; s.p=[]
        r=np.random.default_rng(5)
        for b,(bx,by) in enumerate(BUN):
            a=np.linspace(-PH,PH,NG[b]); X,Y,f=grid(a,a); Z=terrain(X+bx,Y+by); L_=np.stack([np.where(np.hypot(X-(cx-bx),Y-(cy-by))<LR*1.02,logtop(k,X,Y,b),-9.) for k,(cx,cy) in enumerate(logs(b))]); d=np.stack([np.hypot(X-(cx-bx),Y-(cy-by)) for cx,cy in logs(b)]); n1=vn(X+b*7,Y,.55,5,40+b); R_=np.hypot(X,Y); a_=np.arctan2(Y,X); edge=2.18+.16*vn(np.cos(a_)*2+b*5,np.sin(a_)*2,1.,3,44)
            n_=len(a); top=np.maximum(L_.max(0),-1.5).reshape(n_,n_).astype(np.float32); kk=int(.16/(a[1]-a[0]))|1; top=cv2.GaussianBlur(cv2.dilate(top,np.ones((kk,kk),np.uint8)),(0,0),kk*.7).ravel(); o=mesh(f'掘り{b}',np.c_[X+bx,Y+by,Z],f,SOILM); s.p.append(dict(o=o,X=X,Y=Y,Z=Z,L=L_,d=d,n=n1,R=R_,e=edge,top=top,b=(bx,by)))
        # 土の粒
        s.cr=[]; import bmesh; ico=[]
        for k in range(4):
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); q=np.array([v.co*(1+.45*MN.noise(v.co*1.1+V((k*7,0,0)))) for v in bm.verts]); fa=np.array([[v.index for v in f_.verts] for f_ in bm.faces]); bm.free(); ico.append((q,fa))
        for b in range(3):
            N_=5200 if b==0 else 2600; x=r.normal(0,1.45,N_); y=r.normal(0,1.45,N_); x=np.where(np.abs(x)>2.5,r.uniform(-2.3,2.3,N_),x); y=np.where(np.abs(y)>2.5,r.uniform(-2.3,2.3,N_),y); sz=np.exp(r.normal(-5.25,.55,N_)).clip(.002,.022); v=[];fs=[];rn=[]
            for i in range(N_): q,fa=ico[i%4]; an=r.uniform(0,6.28); c_,s_=math.cos(an),math.sin(an); w=q*sz[i]*np.array([1.2,1,.75]); v.append(np.c_[w[:,0]*c_-w[:,1]*s_+x[i]+BUN[b][0],w[:,0]*s_+w[:,1]*c_+y[i]+BUN[b][1],w[:,2]+sz[i]*.2]); fs.append(fa+i*len(q))
            v=np.concatenate(v); s.cr.append(dict(o=mesh(f'粒{b}',v,np.concatenate(fs),SOILM,None,False),v=v,x=x,y=y,sz=sz,n=len(ico[0][0]),c=None))
    def dig(s,b,rev,deep=None,shallow=0.,blur=0):
        """rev(p)->0〜1: その場所の土をどれだけ取ったか"""
        p=s.p[b]; r=np.clip(rev(p),0,1); cover=np.maximum(p['Z']+.012,np.maximum(p['top']+.02,-1.36)); low=(deep or DEEP)+.025+.05*p['n']+.02*vn(p['X'],p['Y'],.12,3,47); low=low if not shallow else np.where(p['top']>-1.45,np.maximum(low,p['top']-shallow+.03*p['n']),low); r=cv2.GaussianBlur(r.reshape(int(len(r)**.5),-1).astype(np.float32),(0,0),blur).ravel() if blur else r; bank=sm(-.02,.28,p['R']-p['e']); low=low*(1-bank)+p['Z']*bank; cover=cover*(1-bank)+p['Z']*bank
        z=cover*(1-r)+low*r; z=z-.05*sm(PH-.09,PH,np.maximum(np.abs(p['X']),np.abs(p['Y'])))      # 縁を、まわりの地面の下へもぐらせて継ぎ目を消す
        setz(p['o'],np.c_[p['X']+p['b'][0],p['Y']+p['b'][1],z]); q=s.cr[b]; n=int(round(len(p['X'])**.5)); i=np.clip(np.round((q['x']+PH)/(2*PH)*(n-1)).astype(int),0,n-1); j=np.clip(np.round((q['y']+PH)/(2*PH)*(n-1)).astype(int),0,n-1); zz=z.reshape(n,n)[i,j]; v=q['v'].copy(); v[:,2]+=np.repeat(zz-(r.reshape(n,n)[i,j]>.02)*(r.reshape(n,n)[i,j]<.98)*0,q['n']); setz(q['o'],v)
# ---- 柱 ----
LOGS={}
def mklog(b,k,h=None,mats=None):
    """1本の丸太。h:頭の高さ(なければ、すり減った頭)。h>0の柱は平らに切った頭"""
    cx,cy=np.array(logs(b)[k])-BUN[b]; nr,na=(110,420); ra=(np.linspace(0,1,nr)[1:]**.8); a=np.arange(na)/na*math.tau; RR,A=np.meshgrid(ra,a,indexing='ij'); out=LR*(1+.018*np.sin(3*A+k)+.012*np.sin(7*A+k*2+b)+.010*vn(np.cos(A)*3+k*5,np.sin(A)*3,.5,3,60+b)); x=RR*out*np.cos(A); y=RR*out*np.sin(A)
    if h is None: z=logtop(k,x+cx,y+cy,b); zc=logtop(k,np.array([cx]),np.array([cy]),b)[0]
    else: z=h-.012*sm(.96,1.,RR)+.004*vn(x,y,.05,2,71); zc=h
    base_=-2.7; n=nr-1; v=[(0,0,zc)]; v=np.r_[np.array(v),np.c_[x.ravel(),y.ravel(),z.ravel()]]; seg=60 if h is None else 120; ex=z[-1]; sv=[]
    gro=.012*vn(np.arange(na)/na*40,0*a,1.,4,80+k+b*3)
    for j in range(1,seg+1): t=j/seg; zz=ex*(1-t)+base_*t; rr=1+gro*sm(0,.05,t)+.006*np.sin(zz*2+k); sv.append(np.c_[x[-1]*rr,y[-1]*rr,zz])
    v=np.r_[v,np.concatenate(sv)]; i=np.arange(na); i2=(i+1)%na; f=[np.c_[1+j*na+i,1+(j+1)*na+i,1+(j+1)*na+i2,1+j*na+i2] for j in range(n-1+seg)]; f=np.concatenate(f)
    o=mesh(f'柱{b}{k}',v,f,(mats or (WT,WS))[0]); o.data.materials.append((mats or (WT,WS))[1]); mi=np.zeros(len(f),np.int32); mi[(n-1)*na:]=1; o.data.polygons.foreach_set('material_index',mi); o.location=(BUN[b][0]+cx,BUN[b][1]+cy,0)
    cone=bpy.data.meshes.new('芯'); cone.from_pydata([tuple(q) for q in v[:na+1]],[],[(0,1+j,1+(j+1)%na) for j in range(na)]); cone.materials.append((mats or (WT,WS))[0]); c=bpy.data.objects.new('芯',cone); c.parent=o; S.collection.objects.link(c); LOGS[b,k]=o; return o
# ---- 詰め石 ----
def stones(b,seed=0):
    r=np.random.default_rng(90+b+seed); import bmesh; ro=[]
    for k in range(9):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); q=np.array([v.co*(1+.42*MN.noise(v.co*.9+V((k*9,1,0)))+.16*MN.noise(v.co*2.3+V((k*9,5,0)))+.04*MN.noise(v.co*6+V((k*9,5,0)))) for v in bm.verts]); q=np.sign(q)*np.abs(q)**.72*.93; fa=np.array([[v.index for v in f_.verts] for f_ in bm.faces]); bm.free(); ro.append((q,fa))
    lg=np.array(logs(b))-BUN[b]; pts=[]
    for _ in range(9000):
        an=r.uniform(0,6.28); R_=r.uniform(0,2.12); x,y=R_*math.cos(an),R_*math.sin(an); s=r.uniform(.07,.20) if r.random()<.7 else r.uniform(.16,.27)
        if min(np.hypot(x-lg[:,0],y-lg[:,1]))<LR+s*.62: continue
        if any((x-u)**2+(y-w)**2<((s+t)*.62)**2 for u,w,t in pts): continue
        pts.append((x,y,s))
        if len(pts)>210: break
    v=[];fs=[];rn=[];o=0
    for x,y,s in pts:
        q,fa=ro[r.integers(9)]; E=Matrix.Rotation(r.uniform(0,6.28),3,'Z')@Matrix.Rotation(r.normal(0,.3),3,'X'); w=(q*np.array([1.15,.95,.62])*s)@np.array(E).T; z=DEEP+s*.12+r.uniform(-.02,.06)+(.03 if s<.13 else 0); w=w+np.array([x+BUN[b][0],y+BUN[b][1],min(z,-1.40-s*.5)]); v.append(w); fs.append(fa+o); rn+=[r.random()]*len(q); o+=len(q)
    return mesh(f'石{b}',np.concatenate(v),np.concatenate(fs),STM,rn)
# ---- 水 ----
def watermat(name='水',tint=(.34,.29,.21),bump=.12):
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; o=n['Material Output']; gl=n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*tint,1); fr=nd(n,'ShaderNodeFresnel',IOR=1.33); mx=n.new('ShaderNodeMixShader'); ge=n.new('ShaderNodeNewGeometry'); t=nd(n,'ShaderNodeTexNoise',Scale=5.5,Detail=2); t.noise_dimensions='4D'; t.name='波'; l.new(ge.outputs['Position'],t.inputs['Vector']); bp=nd(n,'ShaderNodeBump',Strength=bump,Distance=.05); bp.name='波高'; l.new(t.outputs[0],bp.inputs['Height'])
    for q in(gl,fr): l.new(bp.outputs[0],q.inputs['Normal'])
    l.new(fr.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(gl.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface']); return m
WAT=watermat()
def water(z=-1.265):
    me=bpy.data.meshes.new('水'); me.from_pydata([(-6,-6,0),(13,-6,0),(13,12,0),(-6,12,0)],[],[(0,1,2,3)]); me.materials.append(WAT); o=bpy.data.objects.new('水',me); o.location.z=z; o.visible_shadow=False; S.collection.objects.link(o); return o
# ---- 掘る道具と、測るための杭と糸 ----
def props():
    st=B('杭',flat('杭','#B79A6C',.8,0,20,.3)); sr=B('糸',flat('糸','#E8E4D8',.7)); r=np.random.default_rng(2)
    px=(-4.35,0.,3.65); py=(-4.25,-.0,3.05,6.1,10.35)
    for x in px[:1]+(4.35,):
        for y in (-4.25,3.05,6.1,10.35) if x<0 else (6.1,10.35): st.box((x,y,.12),(.045,.045,.55)); 
    for y in (6.1,): sr.log((-4.35,y,.30),(4.35,y,.30),.004,.004,6,1)
    sr.log((-4.35,-4.25,.30),(-4.35,10.35,.30),.004,.004,6,1); st.done(); sr.done()
    la=B('はしご',flat('竹','#A98D55',.55,0,8,.3,'#7C6538')); 
    A0,A1=V((3.02,7.4,-1.22)),V((4.30,7.4,.85))
    for d in(-.2,.2): la.log(A0+V((0,d,0)),A1+V((0,d,0)),.024,.022,12,4)
    for i in range(6): p=A0+(A1-A0)*(.1+i*.155); la.log(p+V((0,-.25,0)),p+V((0,.25,0)),.015,.015,10,1)
    la.done()
def sun(az,el,e,col,ang=1.5):
    d=V((math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sl_.energy=e; sl_.color=lin(col)[:3]; sl_.angle=math.radians(ang)
def world(s,col='#C9D6E2'):
    nt=S.world.node_tree; bg=nt.nodes['Background']
    for l_ in list(bg.inputs[0].links): nt.links.remove(l_)
    bg.inputs[0].default_value=lin(col); bg.inputs[1].default_value=s
def aim(p,q,lens,roll=0):
    co.location=p; co.rotation_euler=((V(q)-V(p)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cd.lens=lens

# ---- 地面の砂利と、まわりの杉 ----
def surround():
    r=np.random.default_rng(12); import bmesh; q0=[]
    for k in range(5):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); q0.append((np.array([v.co*(1+.4*MN.noise(v.co+V((k*5,0,0)))) for v in bm.verts]),np.array([[v.index for v in f.verts] for f in bm.faces]))); bm.free()
    N_=60000; x=r.uniform(-9,16,N_); y=r.uniform(-9,16,N_); d=inside(x,y); k=(d<.02)&(r.random(N_)<np.exp(np.minimum(d,0)*.10)); x,y=x[k],y[k]; n=len(x); sz=np.exp(r.normal(-3.75,.35,n)).clip(.010,.05); z=terrain(x,y); A=r.uniform(0,6.28,n); v=[];f=[];rn=[]; m=len(q0[0][0])
    for j,(q,fa) in enumerate(q0):
        i=np.arange(j,n,5); w=q[None]*sz[i,None,None]*np.array([1.2,1,.6]); c_,s_=np.cos(A[i])[:,None],np.sin(A[i])[:,None]; w=np.stack([w[...,0]*c_-w[...,1]*s_+x[i,None],w[...,0]*s_+w[...,1]*c_+y[i,None],w[...,2]+z[i,None]+sz[i,None]*.2],-1); o=sum(len(t) for t in v); v.append(w.reshape(-1,3)); f.append((fa[None]+np.arange(len(i))[:,None,None]*m+o).reshape(-1,3)); rn.append(np.repeat(r.random(len(i)),m))
    gm=STM.copy(); gm.name='砂利'; e=[q for q in gm.node_tree.nodes if q.type=='VALTORGB'][0].color_ramp.elements; [setattr(a_,'color',lin(c_)) for a_,c_ in zip(e,('#4F4A41','#7E776A','#B3AB9B'))]; gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85; mesh('砂利',np.concatenate(v),np.concatenate(f),gm,np.concatenate(rn))
    T_=[cedar(k,24,5200,46,44) for k in range(3)]
    for i in range(120):
        a=r.uniform(0,6.28); R_=r.uniform(24,62); o=bpy.data.objects.new('杉',T_[i%3]); o.location=(3+R_*math.cos(a),3+R_*math.sin(a),-r.uniform(5.5,8.5)); o.scale=(r.uniform(.8,1.15),)*3; o.rotation_euler.z=r.uniform(0,6); o.visible_shadow=False; S.collection.objects.link(o)
