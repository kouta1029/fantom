"""4章の3D。 V:開いた本 / O:大仏殿 / Q:大極殿。 keys9.py 秒数の上限 スレッド数 場面...|f=場面:秒"""
import sys,os
src=open('/root/iz3/keys3.py').read(); i=src.index("def setc(k,u):"); j=src.index("def setup(w,h,th)"); exec(src[:i]); _fl=flat
def flat(*a,**k): k.setdefault('fm',0.); return _fl(*a,**k)
import cv2; sys.path.append('/root/iz3'); from text import line
LEN={'V':168,'O':60,'Q':66,'E':1,'F':1}
def keyf(k): n=LEN[k]; return sorted(set(range(0,n,8))|{n-1})
def page(side):
    """本の1ページ。side 0:左 1:右"""
    H_,W_=1400,1000; r=np.random.default_rng(3+side); n=lambda s:cv2.resize(r.normal(0,1,(H_//s+2,W_//s+2)).astype(np.float32),(W_,H_),interpolation=cv2.INTER_CUBIC); t=.03*n(200)+.02*n(40)+.015*n(6)+.012*n(2); im=np.array([222,204,168],np.float32)*(1+t)[...,None]; ink=np.zeros((H_,W_),np.float32)
    def put(s,sz,x,y,a=.92,step=1.12):
        for i,ch in enumerate(s): m=np.clip(line(ch,sz,800),0,1); h,w=m.shape; y0=int(y+i*sz*step); x0=int(x-w/2); q=ink[y0:y0+h,x0:x0+w]; ink[y0:y0+h,x0:x0+w]=np.maximum(q,m[:q.shape[0],:q.shape[1]]*a)
    def fude(x,y0,y1,sz):          # 読めない、かすれた字の列
        y=y0
        while y<y1:
            for _ in range(r.integers(3,6)): p=(r.uniform(-.4,.4,2)*sz+[x,y]); q=p+r.uniform(-.5,.5,2)*sz; cv2.line(ink,tuple(map(int,p)),tuple(map(int,q)),float(r.uniform(.45,.8)),int(r.integers(2,6)),cv2.LINE_AA)
            y+=sz*1.35
    if side==1: put('口遊',150,800,170); [fude(x,190,1230,40) for x in(560,450,340,230,120)]
    else:
        for x,s in((760,'雲太'),(520,'和二'),(280,'京三')): put(s,190,x,250,.95,1.2); fude(x-20,800,1100,30)
        fude(900,170,1230,36); fude(110,170,1230,36)
    ink=cv2.GaussianBlur(ink,(0,0),1.2)*(1-.2*np.clip(n(5),0,1)); im=im*(1-ink[...,None]*.9)+np.array([34,28,26],np.float32)*ink[...,None]*.9; b=bpy.data.images.new(f'頁{side}',W_,H_); a=np.ones((H_,W_,4),np.float32); a[...,:3]=np.clip(im[::-1]/255,0,1); b.pixels.foreach_set(a.ravel()); b.update(); b.pack(); return b
def pagemat(img):
    m=bpy.data.materials.new(img.name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; t=n.new('ShaderNodeTexImage'); t.image=img; l.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.92; return m
if 'V' in CS:
    GND.hide_render=True
    for side in(0,1):
        s=1 if side else -1; N=40; v=[];uv=[];f=[]
        for lay in range(2):
            for i in range(N+1):
                q=i/N; x=s*q*.19; z=.020*(1-q)**.6*(1-math.exp(-q*30))*1.6+.010*math.sin(math.pi*q)+.004
                for y,w in((-.14,0),(.14,1)): v.append((x if lay==0 else s*q*.193,y*(1 if lay==0 else 1.012),z if lay==0 else 0.)); uv.append((q if side else 1-q,w))
        for i in range(N): a=2*i; f.append((a,a+1,a+3,a+2))
        o_=2*(N+1); f+= [(o_-2,o_-1,2*o_-1,2*o_-2)]+[(2*i,2*i+2,o_+2*i+2,o_+2*i) for i in range(N)]+[(2*i+1,2*i+3,o_+2*i+3,o_+2*i+1) for i in range(N)]
        me=bpy.data.meshes.new('頁'); me.from_pydata(v,[],f); u_=me.uv_layers.new(); [setattr(u_.data[li],'uv',uv[me.loops[li].vertex_index]) for li in range(len(me.loops))]; me.materials.append(pagemat(page(side))); me.materials.append(flat('小口','#B59F78',.95,0,400,.5,'#8F7A56'))
        for k_,p in enumerate(me.polygons): p.material_index=0 if k_<N else 1; p.use_smooth=k_<N
        o=bpy.data.objects.new('頁',me); S.collection.objects.link(o)
    cv=B('表紙',flat('表紙','#2B3A4A',.8,0,200,.3,'#1B2530')); cv.box((0,0,-.004),(.402,.295,.006),bev=.002); cv.done(); dk=B('机',oldwood('机',True)); dk.box((0,0,-.03),(2.4,1.6,.045),bev=.004); D=dk.done()
    area('手前',(.05,-.75,.35),(0,0,.02),.9,.6,'#FFC48C'); area('灯',(-.42,.36,.40),(0,0,0),5.2,.10,'#FFB46A'); area('ふち',(.7,.5,.5),(0,0,0),2.2,.5,'#7FA0CC')
def roof(hw,hd,z0,h,mat,p=1.35,cut=0.,ridge=0.):
    """寄棟の、反った屋根。hw,hd:軒までの幅。ridge:棟の半分の長さ"""
    n,m=121,81; X,Y=np.meshgrid(np.linspace(-hw,hw,n),np.linspace(-hd,hd,m),indexing='ij'); dx=(hw-abs(X))/(hw-ridge); dy=(hd-abs(Y))/hd; d=np.clip(np.minimum(dx,dy),0,1); e=np.clip(1-np.abs(dx-dy)*3,0,1)*(1-d)**3; z=z0+h*(d**p*.62+d*.38)+e*h*.05+.10*np.abs(np.sin(np.where(dy<dx,X,Y)*math.pi/1.1))**.5*(d<.985); i=np.arange((n-1)*m).reshape(n-1,m)[:,:-1].ravel(); F=np.c_[i,i+m,i+m+1,i+1]; o=mesh('屋根',np.c_[X.ravel(),Y.ravel(),z.ravel()],F,mat); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.8; s.offset=-1; return o
def hall(W_,D_,tiers,ridge,red=False,bays=9):
    """tiers: (軒の半分の幅,奥行,軒の高さ,屋根の高さ,壁の半分の幅,奥行,壁の下,棟)"""
    ti=flat('かわら','#4E5660',.6,0,1.2,.5,'#39404A'); wo=flat('柱の色','#8C3B24' if red else '#5A3A28',.7,0,2.,.35,'#6E2C1C' if red else '#3E281C'); wh=flat('白壁','#D9D2C2',.9,0,2.,.2,'#BFB6A2'); st=flat('石','#A09A8E',.9,0,1.5,.4,'#7E786D'); g_=flat('金','#C9A24A',.35,.9)
    for hw,hd,z0,h,ww,wd,wb,rg in tiers:
        roof(hw,hd,z0,h,ti,1.35,0,rg); b=B('壁',wh); b.box((0,0,(wb+z0+1)/2),(2*ww-.6,2*wd-.6,z0+1-wb)); b.done(); p=B('柱',wo)
        for q in range(bays+1): x=-ww+2*ww*q/bays; [p.log((x,y,wb),(x,y,z0+.6),.62,.62,14,1) for y in(-wd,wd)]
        for q in range(1,5): y=-wd+2*wd*q/5; [p.log((x,y,wb),(x,y,z0+.6),.62,.62,14,1) for x in(-ww,ww)]
        p.box((0,-wd,z0-.6),(2*ww+1.4,1.,1.)); p.box((0,-wd-.05,wb+(z0-wb)*.55),(2*ww+.6,.6,.7)); p.box((0,-wd-1.6,z0+.1),(2*ww+4,.5,.6)); p.done(); do=B('扉',flat('扉','#2C1D16',.8)); [do.box((-ww+2*ww*(q+.5)/bays,-wd+.1,wb+(z0-wb)*.26),(2*ww/bays-1.8,.3,(z0-wb)*.5)) for q in range(1,bays-1)]; do.done()
    hw,hd,z0,h,_,_,_,rg=tiers[-1]; t=B('棟',ti); t.box((0,0,z0+h+.4),(2*rg+1.6,1.5,1.6),bev=.2); t.done(); s=B('しび',g_); [s.log((q*rg,0,z0+h+.8),(q*(rg-.7),0,z0+h+3.6),1.0,.42,14,1) for q in(-1,1)]; s.done(); b=B('壇',st); b.box((0,0,.9),(W_,D_,1.8),bev=.1); [b.box((0,-D_/2-.45-.45*q,.9-.18*q-.1),(14,.5,1.8-.36*q)) for q in range(5)]; b.done()
if set(CS)&{'O','E'}: hall(96,60,[(46.,29.,14.5,7.5,41.,24.,1.8,26.),(37.,20.5,30.,14.2,30.5,14.5,20.,17.)],0,False,11)
if set(CS)&{'Q','F'}: hall(64,34,[(29.,15.5,12.5,10.5,25.,11.,1.8,17.5)],0,True,9)
if set(CS)&{'O','Q'}:
    from bpy import data as D_; GND.scale=(8,8,1); r_=np.random.default_rng(6); pm=flat('木立','#2F3B2C',.95,0,.5,.6,'#1C251C'); v=[];f=[]
    ico=bpy.data.meshes.new('i'); import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); bm.to_mesh(ico); bm.free(); V0=np.empty(len(ico.vertices)*3,np.float32); ico.vertices.foreach_get('co',V0); V0=V0.reshape(-1,3); F0=np.array([tuple(p.vertices) for p in ico.polygons])
    for i in range(230): a=r_.uniform(-1,1)*230; y=r_.uniform(70,170); s=r_.uniform(6,12); o0=len(v)*len(V0); w=V0*(1+.25*np.sin(V0[:,[0]]*7+i)*np.sin(V0[:,[2]]*6+i*2)); v.append(w*[s,s,s*.9]+[a,y,s*.55]); f.append(F0+o0)
    mesh('木立',np.concatenate(v),np.concatenate(f),pm)
    from actors import person; P0=person('stand')
    for x,y,a in ((-9.,-46.,2.9),(-7.6,-45.4,3.4),(12.,-44.,3.0),(3.4,-41.,3.2),(-19.,-52.,2.2),(22.,-49.,-2.3)) if 'O' in CS else ((-6.,-33.,3.0),(-4.7,-32.4,3.3),(9.,-31.,2.8),(1.6,-26.,3.2),(-14.,-36.,2.4)):
        E=P0.copy(); S.collection.objects.link(E); E.location=(x,y,0); E.rotation_euler=(0,0,a)
        for c in P0.children:
            if 'ルメ' in c.name or 'つば' in c.name: continue
            q=c.copy(); S.collection.objects.link(q); q.parent=E
    for c in [P0,*P0.children]: c.hide_render=True
def setc(k,u):
    T=LEN[k]/24; fg=dict(den=0.,base=.01,glow=0.)
    if k=='V': world(.03,'#8FA6C4'); sun(150,50,.0,'#FFFFFF'); e=ss(-.2,3.6,u); g=ss(3.3,6.6,u); P=lp(lp((.20,-.46,.44),(.10,-.30,.30),e),(-.085,-.13,.265),g); Q=lp(lp((.02,-.01,0),(.06,.02,0),e),(-.095,.022,0),g); aim(P,Q,38)
    elif k in 'EF': world(.75,'#D6DCE2'); sun(-125,35,2.4,'#FFFFFF',2.); aim((0,-900,23.),(0,0,23.),253)
    else: world(.55,'#C2CCD6'); sun(-138,14,3.0,'#FFD2A0',2.); e=ss(-.4,T+.4,u); (aim(lp((-34.,-98.,5.),(-24.,-94.,8.),e),lp((2.,0,20.),(0,0,21.),e),24) if k=='O' else aim(lp((22.,-62.,3.6),(16.,-58.,5.),e),(0,0,12.),25))
    setfog(co.location,**fg)
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=co.location[i]
exec(src[j:])
