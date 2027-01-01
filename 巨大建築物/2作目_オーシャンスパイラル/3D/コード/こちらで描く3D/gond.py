from human import *
"""ゴンドラの中。A=正面 B=斜め C=窓のすぐ前。窓は長円、厚い縁とボルト"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 32; h=W*9//16; s=reset(); s.world.node_tree.nodes['Background'].inputs[1].default_value=0
WW,WH,CR,CZ=1.25,.66,.62,1.52  # 半幅、半高、角の丸み、中心の高さ
def rr(off,n=24):
    p=[]; a,b,r=WW+off,WH+off,CR+off
    for cx,cz,a0 in((a-r,b-r,0),(-(a-r),b-r,90),(-(a-r),-(b-r),180),(a-r,-(b-r),270)):
        for i in range(n+1): t=math.radians(a0+90*i/n); p.append((cx+r*math.cos(t),CZ+cz+r*math.sin(t)))
    return p
def band(name,prof,m):
    """(外へのずれ, y)の並びを窓のまわりに回す"""
    R=[rr(o) for o,_ in prof]; n=len(R[0]); v=[(x,prof[k][1],z) for k in range(len(prof)) for x,z in R[k]]; f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]
    o=mesh(name,v,f,m,smooth=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle()>.5: e.smooth=False
    bm.to_mesh(o.data); bm.free(); return o
wl=bump(mat('panel','#A9ADAA',.55),2.2,8,.08,.004,col_var=.12,rough_var=.12); st=bump(mat('steel','#717A7E',.32,.9),8,8,.12,.002,rough_var=.12); dk=bump(mat('dark','#1C2225',.5,.3),12,6,.15,.002,rough_var=.12); rb=mat('rubber','#0C0E0F',.7)
band('in',[(.42,-.001),(.17,-.001),(.17,-.045),(.15,-.065),(.03,-.065),(.0,-.045),(.0,.05)],st); band('in',[(.0,.05),(.02,.06),(.045,.40),(.06,.42)],dk); band('in',[(.0,.034),(-.022,.040),(-.022,.056),(.0,.062)],rb)
for x,z in rr(.092,5): cyl('in',.0165,.022,(x,-.072,z),dk,(math.pi/2,0,0),6,smooth=False)
# 壁: 窓の穴をあけた板
o_=rr(.40); v=[(x,0,z) for x,z in o_]; n=len(v); q=[]
for x,z in o_: t=math.atan2(z-CZ,x); k=min(3.4/max(abs(math.cos(t)),1e-6),2.2/max(abs(math.sin(t)),1e-6)); q.append((math.cos(t)*k,0,CZ+math.sin(t)*k))
mesh('in',v+q,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],wl)
for x in(-2.25,2.25): box('in',(.05,.012,4.4),(x,-.004,1.5),dk)
box('in',(8,.10,.10),(0,-.05,2.62),dk,bev=.02); box('in',(8,.03,.035),(0,-.10,2.60),emi('strip','#FFC58A',3.0)); box('in',(8,5,.06),(0,-2.4,2.92),wl); fl=bump(mat('floor','#23292C',.35),3,6,.1,.004,rough_var=.12); box('in',(8,5,.06),(0,-2.4,-.03),fl)
tube('in',[(-3.2,-.17,.80),(3.2,-.17,.80)],.021,st,16); [tube('in',[(x,-.17,.80),(x,0,.76)],.012,st,10) for x in(-2.6,-1.3,0,1.3,2.6)]
se=bump(mat('seat','#6E4630',.62),90,4,.12,.0015,rough_var=.08); box('in',(3.6,.52,.12),(0,-.42,.42),se,bev=.05,seg=4); box('in',(3.6,.06,.36),(0,-.17,.20),dk)
box('in',(8,.1,4),(0,-4.6,1.5),wl); [box('in',(.1,5,4),(x,-2.4,1.5),wl) for x in(-3.3,3.3)]; [box('in',(.9,.02,.05),(x,-4.54,2.2),emi('strip','#FFC58A',5.)) for x in(-2,0,2)]
light('AREA','strip',(0,-.22,2.56),9,'#FFC58A',3.4,rot=(math.radians(12),0,0),size_y=.05); light('AREA','strip',(0,-3.6,2.84),16,'#FFC58A',2.6,rot=(0,0,0),size_y=.3); se_=light('AREA','sea',(0,.75,CZ+.15),40,'#5FB8DE',2.5,rot=(math.radians(-90),0,0),size_y=1.4); se_.visible_camera=False
mir=mat('mirror','#FFFFFF',.012,1); pane=mesh('pane',[(x,.045,z) for x,z in rr(.02)],[tuple(range(len(rr(.02))))],mir)
sol=['in','man','bk']
def out(tag,refl=True,man=True):
    camjson(tag); rlay(tag+'_strip',W,h,spp,lights=['strip'],hide=['pane','face'],aux=True); rlay(tag+'_sea',W,h,spp,lights=['sea'],hide=['pane','face'])
    if refl:
        for o in s.objects:
            if o.name.startswith('pane'): o.visible_shadow=False
        rlay(tag+'_refl',W,h,spp,lights=['strip'],holdout=['in','man'],hide=['zz'])
if K=='A':
    human((-.86,-1.02,0),1.70,.10,'man','#27323A','#1A2024',seed=2,name='man',pose=dict(head=(.004,.018,.925))); camera((.42,-3.15,1.60),(.02,0,1.50),30); out('gA')
if K=='A3':
    # 4-1: 窓の前に立つ人の肩越し。暗くなると、ガラスに顔が映る
    import head2; head2.head((-.27,-.74,1.555),0,name='face'); camera((.50,-1.98,1.63),(-.02,0,1.50),31,fstop=2.8,focus=2.2); camjson('gA3'); light('AREA','face',(-.95,-.30,1.95),1.5,'#FFCB98',.30,target=(-.27,-.66,1.54))
    rlay('gA3_strip',W,h,spp,lights=['strip'],hide=['pane'],aux=True); rlay('gA3_sea',W,h,spp,lights=['sea'],hide=['pane']); [setattr(o,'visible_shadow',False) for o in s.objects if o.name.startswith('pane')]; [setattr(o,'visible_camera',False) for o in s.objects if o.name.startswith('face')]
    rlay('gA3_refl',W,h,spp,lights=['strip'],holdout=['in']); rlay('gA3_key',W,h,spp,lights=['face'],holdout=['in'])
if K=='B':
    human((.95,-.98,0),1.62,-.35,'woman','#4A342E','#22272C',seed=3,name='man'); camera((-1.55,-2.35,1.50),(.30,0,1.50),27); out('gB')
if K=='C': camera((.10,-1.42,1.54),(0,0,1.52),22); out('gC')
