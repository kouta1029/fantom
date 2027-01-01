from g_window import *
from human import human
"""広間の4カット: 3-1 朝の大窓 / 2-1 夜のロビー / 3-3b 横長の枠 / 3-5a 床の光"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 24; h=W*9//16; s=reset()
solid=['fr','rib','hub','floor','ceil','back','side','post','hand','gr','bench','sofa','plant','col','desk']
def sofa(x,y,r=0,col='#4A3A2E',l=2.6):
    m=bump(mat('sofa',col,.8),30,4,.12,.004); c=math.cos(r);q=math.sin(r)
    def P(a,b,z): return (x+a*c-b*q,y+a*q+b*c,z)
    box('sofa',(l,.9,.26),P(0,0,.27),m,(0,0,r),.07,3); box('sofa',(l,.24,.55),P(0,-.36,.50),m,(0,0,r),.09,3)
    for a in(-l/2+.1,l/2-.1): box('sofa',(.22,.9,.42),P(a,0,.38),m,(0,0,r),.08,3)
def plant(x,y,hh=2.4,seed=1):
    r=random.Random(seed); lathe('plant',[(0,0),(.26,0),(.36,.55),(.33,.55),(.30,.48),(0,.48)],mat('pot','#1B2023',.4),32,(x,y,0)); m=mat('leaf','#1D4A2C',.45); v=[];f=[]
    for i in range(46):
        a=r.uniform(0,6.28); el=r.uniform(.35,1.35); L=hh*r.uniform(.45,.85); w=L*.055; p=[];n=9
        for j in range(n+1):
            u=j/n; rr=L*u*math.cos(el)*(1+.25*u); z=.5+L*u*math.sin(el)-L*.42*u*u; ww=w*math.sin(math.pi*min(1,u*.92+.08))**.7; k=len(v); v+=[(x+rr*math.cos(a)-ww*math.sin(a),y+rr*math.sin(a)+ww*math.cos(a),z),(x+rr*math.cos(a)+ww*math.sin(a),y+rr*math.sin(a)-ww*math.cos(a),z)]
            if j: f.append((k-2,k-1,k+1,k))
    mesh('plant',v,f,m,smooth=True)
if K=='3-1':
    world('#4FC0E6','#0B62A0','#042C58','#010A1C',st=1.1,rays=.3); lattice(2,2); hall()
    human((-7.6,-20.5,0),1.74,.06,'man','#1B242A','#12171B',seed=2)
    light('SUN','day',(0,0,50),2.2,'#7FD4F0',math.radians(5),rot=(math.radians(-36),0,math.radians(8)))
    camera((1.5,-45,1.7),(0.5,0,7.2),23,shift=(0,.075)); camjson('s31')
    rlay('s31_in',W,h,spp,hide=['person','gl'],aux=True); rlay('s31_man',W,h,spp,holdout=solid,hide=['gl'])
if K=='2-1':
    world('#1B6E9E','#0A3A66','#031A36','#010610',st=.30,rays=.1); lattice(2,2); hall(); R=random.Random(4)
    for x,y,r in((-9,-27,.5),(-5.4,-24.6,-1.0),(8,-25,-.4),(12.5,-22.5,1.0),(-16,-18,.2),(18,-15,.1)): sofa(x,y,r+math.pi)
    for i,(x,y) in enumerate(((-12.4,-28),(14.6,-27),(-20,-14),(21,-19),(3.2,-12))): plant(x,y,2.6,i)
    for i,(x,y,f,h_,k,c) in enumerate(((-3.1,-15,.3,1.75,'man','#26323A'),(-2.35,-15.3,-.5,1.62,'woman','#5A3A34'),(9.6,-12,.2,1.7,'man','#3A3F42'),(-14,-12.5,1.2,1.60,'woman','#2E4A52'),(5.4,-19.5,2.5,1.72,'man','#30343A'))): human((x,y,0),h_,f,k,c,seed=i+1)
    lamps=[]
    for i in range(34):
        while True:
            x,y=R.uniform(-22,22),R.uniform(-31,-8)
            if all((x-a)**2+(y-b)**2>13 for a,b,*_ in lamps) and abs(x)+.0>1.2: break
        z=R.uniform(5.2,15.5); r=R.choice((.26,.34,.46)); lamps.append((x,y,z,r))
        L=light('POINT','lamp',(x,y,z),430*(r/.34)**1.3,'#FFB066',r*.9); L.visible_glossy=False
    import json; json.dump(lamps,open('/home/claude/bl/lay/s21_lamps.json','w'))
    camera((.6,-41,1.55),(-.2,0,6.8),24,shift=(0,.03)); camjson('s21')
    rlay('s21_lamp',W,h,spp,lights=['lamp'],world=0,hide=['gl'],aux=True); rlay('s21_sea',W,h,spp,lights=[],hide=['gl'])
if K=='3-3b':
    world('#4FC0E6','#0B62A0','#042C58','#010A1C',st=1.1,rays=.3); lattice(3,3,bw=1.9); hall(depth=120)
    human((-9,-30,0),1.74,.06,'man','#1B242A','#12171B',seed=2)
    light('SUN','day',(0,0,50),2.2,'#7FD4F0',math.radians(5),rot=(math.radians(-36),0,math.radians(8)))
    camera((0,-70,1.9),(0,0,16),25.5,shift=(0,.0)); camjson('s33')
    rlay('s33_in',W,h,spp,hide=['gl','person'],aux=True); rlay('s33_man',W,h,spp,holdout=solid,hide=['gl'])
if K=='3-5a':
    world('#4FC0E6','#0B62A0','#042C58','#010A1C',st=.55,rays=.3); lattice(2,2); hall(); fm=bpy.data.materials['floor'].node_tree.nodes; fm['Brick Texture'].inputs['Color1'].default_value=srgb('#56666E'); fm['Brick Texture'].inputs['Color2'].default_value=srgb('#4C5B63'); fm['Brick Texture'].inputs['Mortar'].default_value=srgb('#1B2226')
    human((1.2,-14.5,0),1.74,.25,'man','#1B242A','#12171B',seed=2); human((1.85,-14.25,0),1.12,-.25,'kid','#5A4A2C','#1E262C',seed=3)
    light('SUN','day',(0,0,50),7.5,'#8FE0F4',math.radians(1.2),rot=(math.radians(-40),0,math.radians(14)))
    camera((-7.5,-30.5,8.4),(1.6,-13.5,0.4),32); camjson('s35')
    rlay('s35_sun',W,h,spp,lights=['day'],world=0,hide=['gl'],aux=True); rlay('s35_sky',W,h,spp,lights=[],hide=['gl'])
