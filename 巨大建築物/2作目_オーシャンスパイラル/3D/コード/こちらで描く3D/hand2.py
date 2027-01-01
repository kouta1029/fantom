from human import *
from numba import prange
"""手(作り直し)。指ごとに1本のなめらかな太さの曲線を通し、手の甲・親指の付け根・指のまたを薄くつなぐ。
座標: 右手を甲の側(-y)から見る。指が上(+z)、親指が左(-x)、窓の面が y=0。単位 m"""
def _cr(P,n):
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(len(P)-1):
        a,b,c,d=Q[i:i+4]; t=np.linspace(0,1,n,endpoint=False)[:,None]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
@njit(fastmath=True,cache=True,parallel=True)
def _chains(G,S,I,K,o):
    """S: 線分(ax,ay,az,ra, bx,by,bz,rb, 前後のつぶし) I: 部品ごとの(始まり,終わり) K: つなぎの丸み"""
    for i in prange(G.shape[0]):
        x,y,z=G[i]; d=1e3
        for c in range(I.shape[0]):
            q=1e3
            for j in range(I[c,0],I[c,1]):
                ax,ay,az,ra,bx,by,bz,rb,yr=S[j]
                if abs(z-az)-.03>q or abs(x-ax)-.03>q: continue
                uy=(by-ay)/yr; ux=bx-ax; uz=bz-az; py=(y-ay)/yr; L=ux*ux+uy*uy+uz*uz+1e-12; h=((x-ax)*ux+py*uy+(z-az)*uz)/L; h=0. if h<0 else (1. if h>1 else h)
                e=math.sqrt((x-ax-ux*h)**2+(py-uy*h)**2+(z-az-uz*h)**2)-(ra+(rb-ra)*h)
                if e<q: q=e
            k=K[c]; h=max(k-abs(d-q),0.)/k if d<900 else 0.; d=min(d,q)-h*h*k*.25
        o[i]=d
def right(spread=1.,press=1.):
    """部品の一覧 [(点の列 x,y,z,r), つぶし, 丸み]"""
    B=[(-.0315,.0880),(-.0105,.0935),(.0100,.0900),(.0285,.0810)]; L=[(.0470,.0265,.0175),(.0515,.0305,.0185),(.0475,.0290,.0185),(.0370,.0210,.0165)]; A=[-.175,-.040,.075,.250]; R=[1.,1.03,.965,.845]; C=[];F=[]
    T=[(-.016,.008),(-.005,.006),(.006,.006),(.016,.008)]
    for (bx,bz),(tx,tz),r in zip(B,T,(.0125,.0128,.0122,.0112)): C.append((_cr([(tx,-.0205,tz-.02,.0140),(tx,-.0195,tz+.012,.0135),((tx+bx)/2,-.0205,(tz+bz)/2,r),(bx,-.0190,bz,r*.93)],8),.92,.016))
    for (bx,bz),l,a,s in zip(B,L,A,R):
        a*=spread; u=np.array([math.sin(a),0,math.cos(a)]); p0=np.array([bx,-.0178,bz]); p1=p0+u*l[0]+[0,.0028,0]; a2=a*.93; u=np.array([math.sin(a2),0,math.cos(a2)]); p2=p1+u*l[1]+[0,.0042,0]; a3=a*.80; u=np.array([math.sin(a3),0,math.cos(a3)]); p3=p2+u*l[2]+[0,.0018,0]
        m=lambda p,q,t:p+(q-p)*t; pts=[(p0,.0106),(m(p0,p1,.45),.0098),(p1,.0099),(m(p1,p2,.5),.0089),(p2,.0087),(m(p2,p3,.55),.0082),(p3,.0070)]
        F.append((p0,p1,p2,p3,s)); C.append((_cr([(*p,r*s) for p,r in pts],7),.92,.0055))
    # 指のまた
    for i in range(3):
        a,b=F[i],F[i+1]; p=a[0]+(a[1]-a[0])*.44; q=b[0]+(b[1]-b[0])*.44; m=(p+q)/2-[0,0,.0050]; C.append((_cr([(*(p+[0,.002,0]),.0052),(*m,.0050),(*(q+[0,.002,0]),.0052)],5),.80,.009))
        p=a[0]+(a[1]-a[0])*.16; q=b[0]+(b[1]-b[0])*.16; C.append((_cr([(*p,.0085),(*((p+q)/2),.0082),(*q,.0085)],4),.85,.010))
    # 親指
    th=[(-.020,-.0225,.016,.0150),(-.034,-.0215,.036,.0140),(-.0475,-.0190,.0565,.0120),(-.0590,-.0170,.0715,.0110),(-.0672,-.0150,.0835,.0112),(-.0738,-.0130,.0950,.0103),(-.0790,-.0118,.1050,.0082)]; C.append((_cr(th,7),.90,.012)); F.append((np.array(th[2][:3]),np.array(th[4][:3]),np.array(th[4][:3]),np.array(th[6][:3]),1.12))
    C.append((_cr([(-.0400,-.0185,.0520,.0085),(-.0352,-.0180,.0650,.0075),(-.0325,-.0180,.0790,.0082)],5),.85,.016))
    # 親指の付け根のふくらみ、小指側のふくらみ
    C.append((_cr([(-.022,-.0150,.020,.0135),(-.031,-.0140,.040,.0125),(-.036,-.0150,.056,.0090)],5),.9,.014)); C.append((_cr([(.020,-.0150,.006,.0125),(.0275,-.0140,.030,.0120),(.0300,-.0150,.060,.0105)],6),.95,.014))
    # 手首と腕(奥の手元へ、少し手前に引く)
    for s in(-1,1): C.append((_cr([(s*.0125,-.0230,.012,.0150),(s*.0118,-.0250,-.012,.0156),(s*.0120,-.0285,-.036,.0158),(s*.0118,-.0320,-.058,.0140)],7),1.05,.020))
    for i,(a,b) in enumerate(zip(B[:-1],B[1:])): C.append((_cr([((T[i][0]+T[i+1][0])/2,-.0200,.018,.0122),((T[i][0]+T[i+1][0]+a[0]+b[0])/4,-.0208,.050,.0122),((a[0]+b[0])/2,-.0192,(a[1]+b[1])/2-.010,.0104)],7),.92,.014))   # 骨と骨の間を埋めて、甲をなだらかに
    # 甲のすじ
    for (bx,bz),t in zip(B,((-.010,.010),(-.004,.008),(.003,.008),(.009,.010))): C.append((_cr([(t[0],-.0335,t[1],.0013),((t[0]+bx)/2,-.0321,(t[1]+bz)/2,.0014),(bx,-.0296,bz-.006,.0017)],8),1.,.0055))
    for (bx,bz),r in zip(B,(1.,1.05,.95,.85)): C.append((_cr([(bx,-.0245,bz-.004,.0052*r),(bx,-.0245,bz+.005,.0050*r)],2),1.,.010))
    return C,F
def pack(C):
    S=[];I=[]
    for p,yr,k in C: n=len(p)-1; I.append((len(S),len(S)+n)); S+=[(*p[i],*p[i+1],yr) for i in range(n)]
    return np.array(S,np.float64),np.array(I,np.int64),np.array([c[2] for c in C],np.float64)
def field(G,C): o=np.empty(len(G),np.float32); _chains(np.ascontiguousarray(G,dtype=np.float64),*pack(C),o); return o
def build(m,res=.0010,name='hand'):
    C,F=right(); lo=np.array([-.10,-.066,-.135]);hi=np.array([.062,.004,.216]); n=np.ceil((hi-lo)/res).astype(int); g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*res for i in range(3)],indexing='ij'),-1).reshape(-1,3); d=field(g,C)
    # 関節のしわ(甲の側だけ、横向き)と、肌のわずかな凹凸
    for i,(p0,p1,p2,p3,s) in enumerate(F):
        for c,a,b,w,am in((p1,p0,p2,.0060,.00020),(p2,p1,p3,.0042,.00016)) if i<4 else ((p1,p0,p3,.0060,.00018),):
            u=(b-a)/np.linalg.norm(b-a); q=(g-c)@u; e=np.linalg.norm(g-c-q[:,None]*u,axis=1); sel=(np.abs(q)<w*2.4)&(e<.016)&(g[:,1]<c[1]); x=(g[sel]-c); d[sel]+=(am*np.sin(q[sel]*2*math.pi/.0019+1.6*np.sin(x[:,0]*420+i))*np.exp(-(q[sel]/w)**2)*np.clip((c[1]-g[sel,1])/.006,0,1)).astype(np.float32)
    r=np.random.default_rng(3); 
    for q in range(4): f=r.normal(0,1,3)*170*(1+q*.7); d+=(.00003/(1+q*.5)*np.sin(g@f+r.uniform(0,6.28))).astype(np.float32)
    # 窓に触れる面は平ら
    d=np.maximum(d,(g[:,1]+.0012).astype(np.float32)); v,f,_,_=measure.marching_cubes(d.reshape(n),0); v=v*res+lo; me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f[:,::-1].tolist()); me.update()
    # 爪: 指先の甲側。色と、つやの違いを頂点の値で渡す
    nail=np.zeros(len(v)); dp=np.zeros((len(v),3))
    for i,(p0,p1,p2,p3,s) in enumerate(F):
        u=(p3-p2)/np.linalg.norm(p3-p2); b=np.array([0,-1.,0]) if i<4 else np.array([-.62,-.78,0]); b=b-u*(b@u); b/=np.linalg.norm(b); sx=np.cross(u,b); r_=.0071*s; q=v-p3; a=q@u; c=q@sx; h=q@b; w=r_*.74; L0,L1=-.0052*s,.0058*s
        ex=np.abs(c)/w; ey=np.where(a>0,a/L1,a/L0); k=np.clip((1.04-np.power(ex**3.2+ey**2.8,1/3.))*7,0,1)*(h>.0015); nail=np.maximum(nail,k); dp+=b[None]*(k*.00028)[:,None]
    v2=v+dp; me.vertices.foreach_set('co',v2.ravel()); at=me.attributes.new('nail','FLOAT','POINT'); at.data.foreach_set('value',nail.astype(np.float32)); o=obj(name,me,m,smooth=True); c=o.modifiers.new('sm','SMOOTH'); c.iterations=2; c.factor=.4; return o
def skin():
    m=mat('skin2','#C08F74',.46,spec=.42); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.22; b.inputs['Subsurface Radius'].default_value=(.010,.0035,.0018); b.inputs['Subsurface Scale'].default_value=.5
    n,l=nodes(m); tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=34; t.inputs['Detail'].default_value=7; l.new(tc.outputs['Object'],t.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; c=srgb('#C08F74')[:3]; e[0].position=.30; e[0].color=(c[0]*.90,c[1]*.80,c[2]*.77,1); e[1].position=.68; e[1].color=(c[0]*1.04,c[1]*1.03,c[2]*1.02,1); l.new(t.outputs[0],r.inputs[0])
    a=n.new('ShaderNodeAttribute'); a.attribute_name='nail'; x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(a.outputs['Fac'],x.inputs[0]); l.new(r.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*srgb('#C99A84')[:3],1); l.new(x.outputs[2],b.inputs['Base Color'])
    g=n.new('ShaderNodeMapRange'); g.inputs['To Min'].default_value=.46; g.inputs['To Max'].default_value=.22; l.new(a.outputs['Fac'],g.inputs['Value']); l.new(g.outputs[0],b.inputs['Roughness'])
    v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=900; l.new(tc.outputs['Object'],v.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.0004; l.new(v.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def sleeve(m,z0=-.030):
    """上着のそで。しわを寄せ、そで口は二重に折る"""
    nu,nv=160,120; r=np.random.default_rng(5); ph=r.uniform(0,6.28,(7,)); V_=[];F_=[]
    def rad(th,s):   # s: そで口からの長さ m
        w=.0345+.105*s+.0016*math.sin(2*th+1); d=.0290+.090*s; e=1/math.sqrt((math.cos(th)/w)**2+(math.sin(th)/d)**2); f=ss1(.010,.045,s); fo=0
        for j in range(6): k=1.5+j*.7; fo+=(math.sin(th*(1+j%3)+s*(62+27*j)*(1 if j%2 else -1)+ph[j]+1.4*math.sin(th*2+j))/(1.2+j*.55))
        return e+f*.0024*fo
    prof=[(-.0,.0055,-.0045)]
    P=[(.012,-.0042),(.002,-.0040),(-.0006,-.0022),(-.0006,.0),(.0025,.0012),(.0190,.0010),(.0205,.0001),(.0220,.0)]+[(.022+.135*(j/(nv-9)),0.) for j in range(1,nv-7)]
    for s,off in P:
        cy=-.0290-.30*max(s,0)-.10*s*s; cz=z0-s
        for i in range(nu): th=2*math.pi*i/nu; R=rad(th,max(s,0))+off; V_.append((R*math.cos(th)+.0015,cy+R*math.sin(th),cz+.0015*math.sin(th+1)))
    n=len(P)
    for j in range(n-1):
        for i in range(nu): a=j*nu+i;b=j*nu+(i+1)%nu; F_.append((a,b,b+nu,a+nu))
    return mesh('sleeve',V_,F_,m,smooth=True)
def ss1(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
if __name__=='__main__':
    K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 48; h=W*9//16; reset()
    build(skin(),res=.0010 if W>900 else .0014); sleeve(bump(mat('sleeve','#222C35',.92),520,3,.22,.0010))
    from g_window import world; world('#63CDEB','#1279B4','#06376A','#010D22',st=1.1,rays=.3); light('AREA','day',(.10,.75,.85),16,'#9ADFF4',1.0,target=(0,0,.07)); light('AREA','room',(.75,-.62,.30),1.1,'#FFC08C',.30,target=(0,0,.04))
    camera((.15,-.585,.100),(-.045,0,.070),42,fstop=3.6,focus=.60)
    if K=='test': rlay('t_day',W,h,spp,lights=['day'],aux=True); rlay('t_room',W,h,spp,lights=['room'],world=0)
    else: camjson('s35b'); rlay('s35c_day',W,h,spp,lights=['day'],aux=True); rlay('s35c_room',W,h,spp,lights=['room'],world=0)
