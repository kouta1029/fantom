# 日本周辺の地図(Natural Earth)と、極から見た地球を作る
import sys,math,os,sqlite3,struct,numpy as np
from PIL import Image,ImageDraw
src=open('../../第1章_宇宙エレベーター/作業/scripts/plates.py',encoding='utf8').read().split('\n')
a=[k for k,l in enumerate(src) if l.startswith("q=os.path.expanduser")][0];b=[k for k,l in enumerate(src) if l.startswith("for (g,) in")][0]
exec('\n'.join(src[a:b]))
W,H,S,K=1920,1080,2,145;LO,LA=136.2,35.7
m=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(m)
pol=Image.new('L',(1800,1800),0);dp=ImageDraw.Draw(pol)
for (g,) in c.execute('select geom from countries'):
    for R in geom(g):
        for j,r in enumerate(R):
            x=((r[:,0]-LO)*K*math.cos(math.radians(LA))+W/2)*S;y=((LA-r[:,1])*K+H/2)*S
            if x.max()>0 and x.min()<W*S and y.max()>0 and y.min()<H*S:d.polygon(list(zip(x,y)),fill=0 if j else 255)
            if r[:,1].max()>0:
                rr=np.cos(np.radians(np.maximum(r[:,1],0)))*900;t=np.radians(r[:,0]);dp.polygon(list(zip(900+rr*np.sin(t),900+rr*np.cos(t))),fill=0 if j else 255)
m.resize((W,H),Image.LANCZOS).save('plates/japan.png');pol.save('plates/polar.png')
