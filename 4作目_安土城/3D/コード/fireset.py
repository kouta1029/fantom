import sys,os,json,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from castle import *
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
Z=ZS
FL=[ # 名前, 多角形, 窓の高さ, 階
 (KI,Z+2.9,0),(ringpts(14.3,11.3),Z+9.3,1),(ringpts(10.6,8.4),Z+15,2),(ringpts(4.4,4.4,8),Z+23.4,3),(ringpts(3.2,3.2),Z+28.6,4)]
def surround():
    r=random.Random(5)
    mesh('g',[(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[(0,1,2,3)],'ground')
    for i in range(170):   # 山の木。遠景は影だけ見える
        a=r.uniform(0,2*math.pi);d=r.uniform(38,95);x,y=d*math.cos(a),d*math.sin(a)
        if -115<math.degrees(math.atan2(y+10,x+8))<-108 and d<80: continue
        if x<-10 and y<-10 and abs(x/38-y/56)*30<16: continue
        h=r.uniform(7,13);V=[];F=[]
        for k in range(130):
            t=r.random()**.8;rr=(1-t)*h*.34+.4;q=r.uniform(0,6.28);c=np.array([x+rr*math.cos(q)*r.random()**.4,y+rr*math.sin(q)*r.random()**.4,h*.18+t*h*.85]);u=np.array([r.gauss(0,1) for _ in range(3)]);v=np.array([r.gauss(0,1) for _ in range(3)]);s=.42;n=len(V);V+=[c-u*s,c+v*s,c+u*s,c-v*s];F.append((n,n+1,n+2,n+3))
        mesh('t',V,F,'leaf');box(x,y,0,.35,.35,h*.8,'wood')
def cam_pts(cam,off=.35):
    s=C.scene;P=[];M=cam.matrix_world.translation
    for poly,z,g in FL:
        n=len(poly)
        for i in range(n):
            a,b=np.array(poly[i]),np.array(poly[(i+1)%n]);l=np.linalg.norm(b-a);d=(b-a)/l;nn=np.array([d[1],-d[0]]);mid=(a+b)/2
            if (M.x-mid[0])*nn[0]+(M.y-mid[1])*nn[1]<=0: continue
            k=max(2,int(l/2.1))
            for j in range(k): p=a+d*l*(j+.5)/k+nn*off;q=w2c(s,cam,Vector((p[0],p[1],z)));P.append([q.x,1-q.y,q.z,g])
    return P
def firelights(g,power):
    poly,z,_=FL[g];n=len(poly);L=[]
    for i in range(n):
        a,b=np.array(poly[i]),np.array(poly[(i+1)%n]);l=np.linalg.norm(b-a);d=(b-a)/l;nn=np.array([d[1],-d[0]]);k=max(1,round(l/5.5))
        for j in range(k): p=a+d*l*(j+.5)/k+nn*1.5;L.append(light('f','POINT',(p[0],p[1],z+.3),power,(1,.36,.07),.45))
    return L
if __name__=='__main__':
    out,W_,H_,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
    s=reset();mats();tenshu();surround();flush()
    cam=camera((-48,-72,8),(0,0,31),29);s.render.resolution_x=W_;s.render.resolution_y=H_;C.view_layer.update()
    json.dump(cam_pts(cam),open(out+'_pts.json','w'))
    world((.010,.018,.040),(.030,.042,.070),1.)
    m=light('moon','SUN',(0,0,0),.35,(.45,.62,1),.02,target=(55,30,-45))
    s.view_layers[0].use_pass_z=True
    shoot(out+'_moon.exr',W_,H_,spp);m.data.energy=0
    world((0,0,0),(0,0,0),0.);wb=M['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for g,pw in enumerate((520,480,420,210,170)):
        L=firelights(g,pw);shoot(f'{out}_f{g}.exr',W_,H_,spp)
        for o in L: D.objects.remove(o)
    wb.default_value=9.;shoot(out+'_win.exr',W_,H_,spp)
    # 建物だけの形（空と分ける）
    s.render.film_transparent=True;s.cycles.samples=16;shoot(out+'_sil.exr',W_,H_,16)
