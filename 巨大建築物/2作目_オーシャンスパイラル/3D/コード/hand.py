from human import *
"""手。関節の位置から、なめらかな立体として作る"""
def handmesh(name,J,k=.010,res=.0011,m=None,loc=(0,0,0),rot=(0,0,0),scale=1.,noise=.00018,extra=(),sleeve=None):
    """J: {'palm':[(p,r)...], 'f':[[p0,p1,p2,p3]...], 'r':[[r0,r1,r2,r3]...]} 単位m"""
    P=[]
    for a,b,r1,r2 in J['palm']: P.append((0,*a,*b,r1,r2,0))
    for f,r in zip(J['f'],J['r']):
        for i in range(3): P.append((0,*f[i],*f[i+1],r[i],r[i+1],0))
    P+=list(extra); o=solid(name,P,k,res,m,noise=noise,ns=520,seed=3,loc=loc); o.rotation_euler=rot; o.scale=(scale,)*3
    c=o.modifiers.new('sm','SMOOTH'); c.iterations=3; c.factor=.5; return o
def skin(name='skinh',col='#C79A7E'):
    m=mat(name,col,.42,spec=.45); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(.012,.004,.002); b.inputs['Subsurface Scale'].default_value=.6
    n,l=nodes(m); tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; t.inputs['Detail'].default_value=8; l.new(tc.outputs['Object'],t.inputs['Vector']); v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=900; l.new(tc.outputs['Object'],v.inputs['Vector']); mx=n.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=.35; l.new(v.outputs['Distance'],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[2]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.28; bp.inputs['Distance'].default_value=.0009; l.new(mx.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    r=n.new('ShaderNodeValToRGB'); c=srgb(col)[:3]; e=r.color_ramp.elements; e[0].position=.35; e[0].color=(c[0]*.86,c[1]*.70,c[2]*.66,1); e[1].position=.62; e[1].color=c+(1,); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); return m
def flat(spread=1.,lift=0.):
    """手のひらを+y向き(窓側)に当てた右手。指が上(+z)。窓の面 y=0、手は y<0"""
    d=-.0115; f=[];r=[]
    base=[(-.031,.092),(-.0105,.098),(.0105,.095),(.0295,.086)]; L=[(.043,.026,.021),(.047,.030,.022),(.044,.028,.022),(.034,.021,.019)]; ang=[-.17,-.045,.075,.24]
    # x: 左が人差し指になるよう、甲側(-y)から見て右手
    for i,((x,z),l,a) in enumerate(zip(base,L,ang)):
        a*=spread; p=[V((x,d-.006,z))]; 
        for j,q in enumerate(l): b=(.05,-.02,.03)[j]; p.append(p[-1]+V((math.sin(a)*q,(-.0035,.0035,.0025)[j],math.cos(a)*q)))
        f.append([tuple(v) for v in p]); w=(.0098,.0102,.0096,.0084)[i]; r.append([w*1.08,w*1.0,w*.93,w*.80])
    t=[V((-.030,d-.010,.030)),V((-.052,d-.008,.055)),V((-.071,d-.004,.080)),V((-.082,d-.001,.103))]; f.append([tuple(v) for v in t]); r.append([.0165,.0135,.0118,.0092])
    palm=[((-.026,d-.008,.028),(-.030,d-.007,.088),.0165,.0125),((-.008,d-.009,.022),(-.010,d-.008,.092),.0170,.0130),((.012,d-.009,.022),(.010,d-.008,.090),.0165,.0125),((.027,d-.007,.026),(.0285,d-.007,.080),.0150,.0115),((-.012,d-.013,.012),(-.006,d-.020,-.060),.0195,.0205),((.014,d-.013,.012),(.012,d-.020,-.060),.0185,.0200),((-.006,d-.020,-.060),(-.004,d-.045,-.26),.0225,.031),((.012,d-.020,-.060),(.012,d-.045,-.26),.0215,.031)]
    kn=[(1,x,d-.018,z-.002,0,0,0,.0095,.0070,.0100) for x,z in base]
    return dict(palm=palm,f=f,r=r),kn
def nails(name,J,m,back=(0,-1,0)):
    for i,(f,r) in enumerate(zip(J['f'],J['r'])):
        a,b=V(f[2]),V(f[3]); u=(b-a).normalized(); n=V(back); n=(n-u*n.dot(u)).normalized(); s_=u.cross(n); c=a.lerp(b,.72)+n*r[3]*.80; w=r[3]*.80; L=r[3]*1.25; v=[];g=[]
        for y in range(9):
            for x in range(9): p=x/8*2-1;q=y/8*2-1; e=1 if q<.3 else math.sqrt(max(0,1-((q-.3)/.75)**2)); v.append(c+s_*p*w*e+u*q*L+n*(r[3]*.30*(1-(p*e)**2*1.6)-.0008*max(0,q)))
        for y in range(8):
            for x in range(8): k=y*9+x; g.append((k,k+1,k+10,k+9))
        o=mesh(name,v,g,m,smooth=True); o.modifiers.new('s','SOLIDIFY').thickness=.0006
if __name__=='__main__':
    K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 48; h=W*9//16; s=reset()
    if K=='3-5b':
        J,kn=flat(1.); m=skin(); handmesh('hand',J,m=m,extra=kn); nails('hand',J,mat('nail','#D9AE98',.25,spec=.6)); sl=fab=bump(mat('sleeve','#2E3B45',.9),420,3,.25,.0012); solid('sleeve',[(0,.004,-.036,-.115,.004,-.062,-.30,.036,.046,0),(0,.004,-.036,-.115,.004,-.035,-.122,.037,.037,0)],.004,.0022,sl,noise=.0009,ns=70)
        from g_window import world; world('#63CDEB','#1279B4','#06376A','#010D22',st=1.1,rays=.3); light('AREA','day',(.12,.9,.75),20,'#8EDCF4',1.1,target=(0,0,.05)); light('AREA','room',(.55,-.75,.35),1.2,'#FFC79A',.4,target=(0,0,.03))
        camera((.20,-.62,.115),(-.055,0,.062),46,fstop=3.2,focus=.655); camjson('s35b'); rlay('s35b_day',W,h,spp,lights=['day'],aux=True); rlay('s35b_room',W,h,spp,lights=['room'],world=0)
