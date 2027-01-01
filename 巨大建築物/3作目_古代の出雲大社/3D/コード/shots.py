import numpy as np
import sys; sys.path.insert(0,'/root/iz' if False else __file__.rsplit('/',1)[0])
from scene import *
def ss(a,b,t): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return a+(b-a)*k
def look(p,yaw,pitch,lens,roll=0):
    """yaw: 0で本殿のほう(+Y)。左が正"""
    y,q=math.radians(yaw),math.radians(pitch); f=V((-math.sin(y)*math.cos(q),math.cos(y)*math.cos(q),math.sin(q))); co.location=p; co.rotation_euler=(f.to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),roll)).to_euler(); cd.lens=lens
AE=5200.; STEP=1.45  # 1秒に登る段数
_ts=np.linspace(0,40,40001); _wk=np.array([1-ss(10.045,10.645,x)+ss(11.65,12.35,x) for x in _ts]); _wk=np.concatenate([[0],np.cumsum(_wk[:-1])*.001])
def walk(t): return float(np.interp(t,_ts,_wk))   # 歩いた時間。10.6〜11.7秒は、立ち止まって息をつく
def gait(t,k=1.): p=walk(t)*STEP*math.pi; return .035*k*math.sin(p)**2+.012*ss(10.3,10.7,t)*(1-ss(11.5,12.,t))*math.sin((t-10.3)*4.2),.022*k*math.sin(p),.004*k*math.sin(p)
def env(t,**k):
    p=co.location; setfog(p,tm=t,**k); 
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=p[i]
_a=bpy.data.lights.new('足元の光','AREA'); _a.shape='RECTANGLE'; _a.size=9; _a.size_y=5; _a.color=(1.,.80,.56); AL=bpy.data.objects.new('足元の光',_a); S.collection.objects.link(AL); AL.visible_camera=False
AL.location=(3.5,Y0+27,deckz(Y0+27)+6.5); AL.rotation_euler=(V((0,Y0+13,deckz(Y0+13)))-AL.location).to_track_quat('-Z','Y').to_euler()
def shot(t):
    """0〜29.1秒の、カメラと霧と光"""
    b,sx,rl=gait(t); y_=Y0+27 if t<6 else Y0+66; AL.location=(3.5,y_,deckz(y_)+6.5); _a.energy=AE if t<6 else (AE*1.1*(1-.4*ss(8,15,t)) if t<15 else 0.)
    if t<6:            # 霧の中、足元の段
        u=t+.0; y=Y0+9+.93*u; look((.25+sx,y,deckz(y)+1.42+b),2-1.5*u/6,lerp(-20,-2,ss(1.2,6,u)),26,rl); sl_.energy=3.0; env(t,den=lerp(.058,.055,u/6),hh=60.,base=.0,glow=.10,nz=1.,zb=0.)
    elif t<15:         # 霧が薄れ、柱が流れる
        u=t-6; w=walk(t)-6; y=Y0+35+1.05*w+.02*w*w; look((-.35+sx,y,deckz(y)+1.55+b),lerp(-3,3,ss(0,9,u)),lerp(3,9,ss(0,8,u)),24,rl); k=ss(0,8.5,u); sl_.energy=lerp(.9,3.2,k); env(t,den=lerp(.085,.022,k**.7),hh=lerp(40,18.,k),base=.0004,glow=lerp(.15,.55,k),nz=1.15,zb=lerp(10,12,k))
    elif t<22:         # 森の上へ。海、そして屋根の影
        u=t-15; y=Y0+76.4+1.15*u; h=ss(2.6,6.6,u); look((-1.2+sx*.8,y,deckz(y)+1.68+b),lerp(64,-2,h),lerp(-2,24,ss(3.0,7.0,u)),lerp(28,21,h),rl); k=ss(-1.5,2.0,u); sl_.energy=3.6; env(t,den=lerp(.07,.020,k),hh=6.,base=.00012,glow=.6,nz=1.,zb=11.)
    else:              # 全体
        u=min(t-22,6.6); k=ss(-1,6.6,u); p=V((lerp(-70,-62,k),lerp(-128,-120,k),lerp(27,30,k))); q=V((0,-26,25.5)); d=q-p; look(p,math.degrees(math.atan2(-d.x,d.y)),math.degrees(math.asin(d.z/d.length)),30); s=ss(.8,2.8,u)*(1-.55*ss(4.2,6.6,u)); sl_.energy=.6+6.2*s; env(t,den=.030,hh=6.,base=.0006,glow=.18+1.0*s,nz=1.,zb=13.)
def setup(w,h,sp,mb=True):
    S.render.resolution_x=w; S.render.resolution_y=h; c.samples=sp; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='16'; S.render.image_settings.exr_codec='ZIP'
def render(t,path): shot(t); S.render.filepath=path; q=time.time(); bpy.ops.render.render(write_still=True); print('T',t,round(time.time()-q,1),flush=True)
