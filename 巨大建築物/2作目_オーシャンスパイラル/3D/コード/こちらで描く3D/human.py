from common import *
from numba import njit
from skimage import measure
@njit(fastmath=True,cache=True)
def _sdf(G,prim,k):
    """prim: 種類,ax,ay,az,bx,by,bz,r1,r2,r3  0=カプセル 1=楕円体 2=楕円錐台"""
    n=G.shape[0]; o=np.empty(n,np.float32)
    for i in range(n):
        x,y,z=G[i]; d=1e3
        for j in range(prim.shape[0]):
            t,ax,ay,az,bx,by,bz,r1,r2,r3=prim[j]
            if t==0:
                ux,uy,uz=bx-ax,by-ay,bz-az; L=ux*ux+uy*uy+uz*uz+1e-9; h=((x-ax)*ux+(y-ay)*uy+(z-az)*uz)/L; h=0. if h<0 else (1. if h>1 else h); q=math.sqrt((x-ax-ux*h)**2+(y-ay-uy*h)**2+(z-az-uz*h)**2)-(r1+(r2-r1)*h)
            elif t==1:
                px,py,pz=x-ax,y-ay,z-az; k0=math.sqrt((px/r1)**2+(py/r2)**2+(pz/r3)**2); k1=math.sqrt((px/r1**2)**2+(py/r2**2)**2+(pz/r3**2)**2)+1e-9; q=k0*(k0-1)/k1
            elif t==3:
                q=math.sqrt((x-ax)**2+(y-ay)**2+(z-az)**2)-r1; h=max(r2-abs(d+q),0.)/r2; d=max(d,-q)+h*h*r2*.25; continue
            else:
                h=(z-az)/(bz-az); hc=0. if h<0 else (1. if h>1 else h); cx=ax+(bx-ax)*hc; cy=ay+(by-ay)*hc; s=r1+(r2-r1)*hc; e=math.sqrt((x-cx)**2+((y-cy)/r3)**2)-s; q=max(e*.9,abs(z-(az+bz)/2)-abs(bz-az)/2)
            # なめらかにつなぐ
            h=max(k-abs(d-q),0.)/k; d=min(d,q)-h*h*k*.25
        o[i]=d
    return o
def solid(name,prims,k,res,m,noise=0,ns=18,seed=0,smooth=True,loc=(0,0,0),rot=0,scale=1.):
    P=np.array(prims,np.float64); lo=np.minimum(P[:,1:4],np.where(P[:,:1]==1,P[:,1:4],P[:,4:7]))-P[:,7:].max(1,keepdims=True)-.03; hi=np.maximum(P[:,1:4],np.where(P[:,:1]==1,P[:,1:4],P[:,4:7]))+P[:,7:].max(1,keepdims=True)+.03
    lo=lo.min(0);hi=hi.max(0); n=np.ceil((hi-lo)/res).astype(int)+1; g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*res for i in range(3)],indexing='ij'),-1).reshape(-1,3); d=_sdf(g,P,k)
    if noise:
        r=np.random.default_rng(seed); a=0
        for q in range(5): f=r.normal(0,1,3)*ns*(1+q*.6); f[2]*=.45; a=a+np.sin(g@f+r.uniform(0,6.28)+1.3*np.sin(g@(f[[1,2,0]]*.6)))/(1+q*.6)
        d=d+a.astype(np.float32)*noise
    v,f,_,_=measure.marching_cubes(d.reshape(n),0); v=(v*res+lo)*scale
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f[:,::-1].tolist()); me.update(); return obj(name,me,m,loc=loc,rot=(0,0,rot),smooth=smooth)
def human(loc,h=1.72,face=0,kind='man',top='#1A2024',pants='#15181B',skin='#B98468',hair='#120E0C',pose=None,seed=1,res=.0075,name='person'):
    kid=kind=='kid'; wo=kind=='woman'; hs=1.32 if kid else 1.; R=random.Random(seed); sw=R.uniform(-.012,.012)
    J=dict(sh=(.101,-.004,.772),el=(.119,-.018,.625),wr=(.121,.016,.500),sh2=(-.101,-.004,.772),el2=(-.120,-.012,.627),wr2=(-.121,.024,.503),hip=(.045,0,.50),kn=(.054,.010,.28),an=(.060,-.008,.055),toe=(.074,.075,.020),hip2=(-.045,0,.50),kn2=(-.050,.004,.28),an2=(-.056,-.018,.055),toe2=(-.074,.062,.020),head=(0,.014,.925 if not kid else .915))
    if kid:
        for q in J: J[q]=(J[q][0]*1.12,J[q][1],J[q][2]*(.955 if q!='head' else 1.))
    if wo:
        for q in('sh','sh2'): J[q]=(J[q][0]*.88,)+J[q][1:]
        for q in('el','el2','wr','wr2'): J[q]=(J[q][0]*.92,)+J[q][1:]
    if pose: J.update(pose)
    c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0); e=lambda a,r:(1,*a,0,0,0,*r); H=J['head']; M=lambda n,col,ro,**k:bump(mat('cl_'+n,col,ro),90,3,.12,.002)
    out=[]; S=dict(loc=loc,rot=face,scale=h,res=res)
    msk=mat('skin',skin,.55); msk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.12
    def hand(w,l):
        a=V(w);b=V(l); d=(a-b).normalized(); return [e(tuple(a+d*.030),(.0145,.021,.033)),c(tuple(a),tuple(a+d*.015),.0155,.015),c(tuple(a+d*.02+V((0,.016,0))),tuple(a+d*.045+V((0,.026,0))),.0065,.005)]
    out.append(solid(name,[e(H,(.043*hs,.053*hs,.064*hs)),e((H[0],H[1]+.012,H[2]-.030*hs),(.030*hs,.036*hs,.030*hs)),c((0,-.004,.815),(H[0]*.7,H[1]*.4,H[2]-.045),.029,.026)]+hand(J['wr'],J['el'])+hand(J['wr2'],J['el2']),.022,m=msk,**S))
    hr=[e((H[0],H[1]-.009,H[2]+.012*hs),(.049*hs,.057*hs,.060*hs))]
    if wo: hr+=[e((H[0],H[1]-.026,H[2]-.030),(.050,.038,.070)),c((H[0],H[1]-.036,H[2]-.03),(0,-.045,.815),.036,.022)]
    out.append(solid(name,hr,.02,m=mat('hair',hair,.45),noise=.0016,ns=60,seed=seed,**S))
    tz=.60 if not wo else .62; jk=[c((0,-.006,.828),(J['sh'][0]*.95,-.004,J['sh'][2]+.004),.030,.032),c((0,-.006,.828),(J['sh2'][0]*.95,-.004,J['sh'][2]+.004),.030,.032),e((0,0,.735),(.094 if not wo else .080,.062,.10)),(2,sw*.3,0,.46 if not wo else .52,0,0,.72,.101 if not wo else .086,.088 if not wo else .070,.66),c(J['sh'],J['el'],.033,.028),c(J['el'],J['wr'],.028,.022),c(J['sh2'],J['el2'],.033,.028),c(J['el2'],J['wr2'],.028,.022),c((0,-.012,.835),(0,.004,.838),.036,.034)]
    out.append(solid(name,jk,.028,m=M('top',top,.85),noise=.0017,ns=26,seed=seed+3,**S))
    if wo: lg=[(2,sw*.4,0,.235,0,0,.56,.118,.074,.80),c(J['kn'],J['an'],.030,.020),c(J['kn2'],J['an2'],.030,.020)]
    else: lg=[c(J['hip'],J['kn'],.053,.040),c(J['kn'],J['an'],.040,.033),c(J['hip2'],J['kn2'],.053,.040),c(J['kn2'],J['an2'],.040,.033),e((0,0,.50),(.088,.060,.050))]
    out.append(solid(name,lg,.018,m=M('pants',pants,.85),noise=.0018,ns=24,seed=seed+5,**S))
    out.append(solid(name,[c((J['an'][0],J['an'][1]-.020,.024),J['toe'],.024,.021),c((J['an2'][0],J['an2'][1]-.020,.024),J['toe2'],.024,.021)],.01,m=mat('shoe','#0B0C0D',.35),**S)); return out
def head_v1(loc,rot=0,skin='#B98468',hair='#100C0A',name='face',res=.0016,top='#222A30'):
    """目鼻のある頭と肩。+yが正面"""
    c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0); e=lambda a,r:(1,*a,0,0,0,*r); d=lambda a,r,k:(3,*a,0,0,0,r,k,0); P=[e((0,-.004,.012),(.074,.094,.098)),e((0,.022,-.050),(.055,.068,.062)),e((0,.070,-.100),(.021,.018,.016))]
    for q in(-1,1): P+=[e((q*.040,.058,-.024),(.026,.024,.022)),c((q*.010,.088,.026),(q*.046,.074,.026),.0125,.0105)]
    P+=[d((q*.0315,.100,.001),.0190,.012) for q in(-1,1)]
    P+=[c((0,.090,.014),(0,.110,-.024),.0072,.0110),c((0,.109,-.026),(0,.104,-.031),.0108,.0095)]+[e((q*.0115,.098,-.030),(.0080,.0100,.0072)) for q in(-1,1)]
    m=mat('faces',skin,.48,spec=.4); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.15; S=dict(loc=loc,rot=rot); solid(name,P,.012,res,m,noise=.00012,ns=400,**S)
    # 目の玉、まぶた、くちびる、耳、首
    solid(name,[e((q*.0310,.0765,.001),(.0128,.0125,.0125)) for q in(-1,1)],.001,res,mat('eyew','#8C8176',.3),**S); solid(name,[e((q*.0312,.0878,-.0006),(.0060,.0022,.0060)) for q in(-1,1)],.001,.0009,mat('iris','#120C08',.12,spec=.8),**S)
    solid(name,[c((q*.0195,.0840,.0042),(q*.0435,.0785,.0036),.0058,.0050) for q in(-1,1)]+[c((q*.0205,.0832,-.0062),(q*.0425,.0780,-.0054),.0034,.0030) for q in(-1,1)],.002,.0010,m,**S)
    lm=mat('lips','#94594C',.45); solid(name,[c((-.021,.0835,-.0610),(-.005,.0935,-.0585),.0038,.0052),c((-.005,.0935,-.0585),(.005,.0935,-.0585),.0052,.0052),c((.005,.0935,-.0585),(.021,.0835,-.0610),.0052,.0038),c((-.018,.0835,-.0675),(0,.0935,-.0690),.0040,.0064),c((0,.0935,-.0690),(.018,.0835,-.0675),.0064,.0040)],.004,.0010,lm,**S)
    hm=bump(mat('hairf',hair,.42),300,5,.6,.002); solid(name,[c((q*.017,.0955,.0225),(q*.048,.0795,.0245),.0034,.0022) for q in(-1,1)],.003,.0010,hm,noise=.0003,ns=600,**S)
    solid(name,[e((q*.077,-.008,-.012),(.0085,.020,.031)) for q in(-1,1)]+[c((0,-.012,-.08),(0,-.030,-.20),.050,.056)],.01,.0022,m,**S)
    solid(name,[e((0,-.020,.030),(.083,.096,.096)),e((0,-.040,-.012),(.080,.066,.075)),e((-.022,.052,.082),(.050,.040,.026)),e((.030,.050,.084),(.044,.040,.024))]+[d((0,.115,-.012),.072,.016)],.012,.0020,hm,noise=.0011,ns=110,seed=4,**S)
    t=bump(mat('topf',top,.85),220,3,.2,.001); solid(name,[c((0,-.03,-.165),(0,-.03,-.19),.066,.072),c((-.03,-.03,-.20),(-.175,-.03,-.255),.055,.062),c((.03,-.03,-.20),(.175,-.03,-.255),.055,.062),e((0,-.03,-.36),(.175,.105,.17)),c((0,-.03,-.40),(0,-.03,-.95),.150,.140),c((-.182,-.03,-.27),(-.215,-.04,-.52),.056,.048),c((.182,-.03,-.27),(.215,-.04,-.52),.056,.048)],.05,.0042,t,noise=.0026,ns=30,seed=8,**S)
if __name__=='__main__':
    s=reset(); bg=s.world.node_tree.nodes['Background']; bg.inputs[0].default_value=srgb('#4A7A96'); bg.inputs[1].default_value=.5; box('floor',(30,30,.2),(0,0,-.1),mat('f','#30383C',.4))
    human((-1.5,0,0),1.74,.2,'man','#2B3A45',seed=1); human((-.5,.2,0),1.62,-.3,'woman','#5A3A34','#262A33',seed=2); human((.35,0,0),1.12,.2,'kid','#8A6A2C','#2A3440',seed=3); human((1.4,0,0),1.76,-.2,'man','#3C3F42',seed=4,pose=dict(el2=(-.16,.09,.72),wr2=(-.15,.215,.80)))
    light('AREA','k',(3,5,4),260,'#BFE8F6',2,target=(0,0,1)); light('AREA','r',(-4,-3,3),160,'#FFC890',1,target=(0,0,1)); camera((0,-5.2,1.4),(0,0,.92),42); render('/home/claude/bl/out/hum',960,540,40)
