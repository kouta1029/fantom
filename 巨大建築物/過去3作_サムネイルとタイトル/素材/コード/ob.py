from base import *
from mathutils import noise as mn
W,sp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; s=start(); world('#0A3A5A',.12); MODE=sys.argv[4]
if MODE=='bed':
    m=bump(mat('mud','#8A8578',.95),2.4,12,.8,.05,col_var=.35); n=260; v=[];f=[]
    for j in range(n):
        for i in range(n): x=-11+22*i/n; y=-3+14*(j/n)**1.6; v.append((x,y,.30*mn.noise(V((x*.5,y*.5,0)))+.10*mn.noise(V((x*1.9,y*1.9,3)))+.03*mn.noise(V((x*7,y*7,6)))))
    f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]; mesh('bed',v,f,m,smooth=True)
    light('POINT','city',(1.75,2.2,1.5),520,'#FFC98A',.8); light('AREA','sky',(-2,3,8),160,'#4AA8E0',6,target=(0,2,0)); camera((0,-6.5,1.35),(0,0,1.95),34)
else:
    r=mat('red','#E01408',.28,.1,emit='#FF1808',es=.55,coat=.6)
    def arrow(ang,r0,L):   # 単位: 高さ720=7.2
        d=V((math.cos(ang),0,math.sin(ang))); c=V((2.38,0,.25)); tip=c+d*r0; o=lathe('a',[(0,0),(.40,.62),(.17,.56),(.17,L),(0,L)],r,48); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.location=tip
    for a in(4,38,72,108,142): arrow(math.radians(a),2.42,1.55)
    light('AREA','k',(-4,-8,7),1500,'#FFFFFF',3,target=(2,0,0)); light('AREA','k2',(8,-3,-4),500,'#FF9060',3,target=(2,0,0)); c=camera((0,-20,0),(0,0,0),50); c.data.type='ORTHO'; c.data.ortho_scale=12.8
png(out,W,sp,0)
