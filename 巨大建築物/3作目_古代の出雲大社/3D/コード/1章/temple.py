"""言い伝えの48mの神殿(形だけ)"""
from base import *
bx,by,bz,ir=B('板',WX),B('桁',WY),B('柱',WZ),B('鉄',IRON)
HW=2.6; sl=math.atan2(RI,TR)
for i in range(NS):                                       # 段: 厚い板を2〜3枚継ぐ
    y=Y0+(i+.5)*TR; z=(i+1)*RI; cut=sorted([R.uniform(-1.2,1.2)] if R.random()<.7 else [R.uniform(-1.6,-.6),R.uniform(.5,1.6)]); xs=[-HW]+cut+[HW]
    for a,b in zip(xs[:-1],xs[1:]): bx.box(((a+b)/2,y+R.uniform(-.018,.018),z-.055+R.uniform(-.012,.008)),(b-a-.012,TR+.05,.11),rx=R.uniform(-.012,.012),rz=R.uniform(-.004,.004),bev=.03)
    bx.box((0,y+TR*.40,z-.16),(2*HW-.2,.06,.20),bev=.01); bx.box((0,y,z-.20),(2*HW-.2,TR,.05),bev=.01)   # 蹴込みの板
P=lambda y,dx,dz:(dx,y,deckz(y)+dz)
n=17
for i in range(n):
    a,b=Y0+i*109/n,Y0+(i+1)*109/n; mid=(a+b)/2; ln=math.hypot(b-a,deckz(b)-deckz(a))
    for x in(-HW-.02,HW+.02): by.box((x,mid,deckz(mid)-.12),(.34,ln-.03,.62),rx=sl,bev=.04); by.box((x,mid,deckz(mid)+1.18),(.17,ln-.02,.17),rx=sl,bev=.05); by.box((x,mid,deckz(mid)+.72),(.09,ln,.13),rx=sl,bev=.03)
    for x in(-1.4,1.4): by.box((x,mid,deckz(mid)-.62),(.42,ln,.55),rx=sl)
    for k in range(3):
        y=a+k*(b-a)/3
        for x in(-HW-.02,HW+.02): bz.box((x,y,deckz(y)+.55),(.20,.20,1.5),bev=.04)
    for x in(-3.6,3.6):                                    # 橋脚: 段の外に立つ太い丸太。頭は手すりより高い
        z=deckz(a); bz.log((x,a,-1),(x,a,z+.95),.74,.66,24,10); ir.log((x,a,z+.52),(x,a,z+.70),.70,.70,24,1,0); ir.log((x,a,z*.5),(x,a,z*.5+.2),.735,.735,24,1,0)
    z=deckz(a); bx.log((-4.4,a,z-1.15),(4.4,a,z-1.15),.40,.38)
    if z>7:
        for q in range(1,int(z//7)+1): bx.log((-4.3,a,z-1.15-7*q+.8),(4.3,a,z-1.15-7*q+.8),.26)
# 本殿
def bundle(x,y,top):
    for k in range(3): q=math.radians(90+120*k); bz.log((x+.78*math.cos(q),y+.78*math.sin(q),-1),(x+.76*math.cos(q),y+.76*math.sin(q),top),.69,.64,22,14)
    z=3.
    while z<top-1: ir.log((x,y,z),(x,y,z+.42),1.47,1.46,30,1,0); z+=5.2
for x in(-6,0,6):
    for y in(-6,0,6): bundle(x,y,FL-.9)
for q,w in((-.65,.9),(-1.65,.0)):
    if w:
        for t in(-6,0,6): bx.box((0,t,FL+q),(19.4,.9,.85)); by.box((t,0,FL+q-.02),(.9,19.4,.8))
for z in(9.,19.):
    for t in(-6,0,6): bx.log((-8,t,z),(8,t,z),.42); by.log((t,-8,z+.8),(t,8,z+.8),.42)
for i in range(38): y=-9.4+i*18.8/37.5; bx.box((0,y+.25,FL-.1),(18.8,.49,.22))
for a in range(4):                                         # 高欄
    for k in range(13):
        t=-9.1+k*18.2/12; x,y=((t,-9.1),(t,9.1),(-9.1,t),(9.1,t))[a]
        if a==0 and abs(x)<HW: continue
        bz.box((x,y,FL+.6),(.2,.2,1.35))
for z,w in((1.2,.2),(.75,.12),(.3,.14)):
    for x in(-9.1,9.1): by.box((x,0,FL+z),(w,19.2,w))
    bx.box((0,9.1,FL+z),(19.2,w,w))
    for s_ in(-1,1): bx.box((s_*(HW+9.6)/2,-9.1,FL+z),(9.6-HW,w,w))
WH=6.2                                                     # 壁
for x in(-6,0,6):
    for y in(-6,6): bz.log((x,y,FL),(x,y,FL+WH+(5.6 if x==0 else 0)),.55,.52,24)
for s_ in(-6,6): bz.log((s_,0,FL),(s_,0,FL+WH),.52,.5,24)
for i in range(12):
    z=FL+.35+i*WH/12
    for x in(-5.95,5.95): by.box((x,0,z),(.16,11.4,WH/12-.02),bev=.02)
    bx.box((0,5.95,z),(11.4,.16,WH/12-.02),bev=.02); bx.box((-3.,-5.95,z),(5.4,.16,WH/12-.02),bev=.02)
for k in range(6): bz.box((.95+k*.86,-6.0,FL+2.4),(.82,.14,4.4),bev=.02)
bx.box((3.1,-6.05,FL+4.8),(5.6,.4,.42)); bx.box((3.1,-6.05,FL+.25),(5.6,.4,.3))
for y in(-6,0,6): bx.log((-7.6,y,FL+WH),(7.6,y,FL+WH),.46)
for x in(-6,6): by.log((x,-9,FL+WH+.55),(x,9,FL+WH+.55),.46)
by.log((0,-9.2,FL+WH+6.0),(0,9.2,FL+WH+6.0),.46)
for y in(-5.98,5.98):
    for i in range(9): w=11.2*(1-i/9.6); bx.box((0,y,FL+WH+.9+i*.56),(w,.14,.54),bev=.02)
# 屋根: 反りのある茅。棟は前後に通る(正面から妻が見える)
zr=FL+WH+7.0; EX=9.0; EL=9.6; nu,nv=60,90
def roofz(u): return zr-7.3*(u**.92)-0.0+1.0*(u**3)*.9
rv=[];ruv=[];rf=[]
def sheet(off,sgn,flip):
    o=len(rv)
    for i in range(nu+1):
        u=i/nu
        for j in range(nv+1):
            w=-1+2*j/nv; e=EL+.7*(1-u); n_=NR.normal(0,.035) if off==0 else 0; rv.append((sgn*(EX*u+(0 if off==0 else -.35)*u),w*e,roofz(u)-off*(1.05 if u<.96 else .95)+n_+.35*abs(w)**6)); ruv.append((w*e,u*11.5,sgn))
    for i in range(nu):
        for j in range(nv): q=(o+i*(nv+1)+j,o+i*(nv+1)+j+1,o+(i+1)*(nv+1)+j+1,o+(i+1)*(nv+1)+j); rf.append(q if flip else q[::-1])
    return o
for sg in(-1,1):
    a=sheet(0,sg,sg<0); b=sheet(1,sg,sg>0); W_=nv+1
    for j in range(nv): rf.append((a+nu*W_+j,a+nu*W_+j+1,b+nu*W_+j+1,b+nu*W_+j))
    for i in range(nu):
        for j in(0,nv): rf.append((a+i*W_+j,a+(i+1)*W_+j,b+(i+1)*W_+j,b+i*W_+j))
me=bpy.data.meshes.new('屋根'); me.from_pydata(rv,[],rf); at=me.attributes.new('sl','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array(ruv,np.float32).ravel()); me.materials.append(TH); me.update(); o=bpy.data.objects.new('屋根',me); S.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
for y in(-EL-.6,EL+.6):                                     # 破風と千木
    for sg in(-1,1):
        pts=[(sg*EX*u,y,roofz(u)-.35) for u in np.linspace(0,1,9)]
        for p,q in zip(pts[:-1],pts[1:]): p,q=V(p),V(q); m_=(p+q)/2; d_=q-p; by.box(m_,(d_.length+.05,.22,.75),ry=-math.atan2(d_.z,d_.x))
        a=math.radians(48); ln=7.2; c_=V((sg*(ln/2-2.9)*math.cos(a)*1.,y+sg*.14,zr+(ln/2-2.9)*math.sin(a)+.45)); by.box(c_,(ln,.24,.52),ry=-sg*a)
bx.box((0,0,zr+.35),(1.7,2*EL+1.2,.5)); 
for y in(-5.5,0,5.5): bx.log((-1.9,y,zr+.95),(1.9,y,zr+.95),.36,.36)
for b_ in(bx,by,bz,ir): b_.done()
print('千木の先',round(zr+.45+(7.2-2.9)*math.sin(math.radians(48)),1))
