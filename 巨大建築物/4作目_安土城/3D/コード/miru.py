"""組み終わったカットを1枚に並べて見る。 miru.py 番号@位置,.. 列"""
import sys,cv2,numpy as np,importlib,edl
P={p['id']:(f'ch{i}',p['f0'],p['n']) for i in range(1,8) for p in importlib.import_module(f'ch{i}').P}
for s in edl.S:
    for k,f0,n in s['sh']: P['f:'+k]=('f',f0,n)
c=int(sys.argv[2]) if len(sys.argv)>2 else 2;w=1920//c;V=[]
for a in sys.argv[1].split(','):
    k,_,u=a.partition('@');d,f0,n=P[k];p=f'fh/{d}/{f0+int(n*float(u or .5)):05d}.jpg';I=cv2.imread(p)
    if I is None: print('ない',a);continue
    I=cv2.resize(I,(w,w*9//16),interpolation=cv2.INTER_AREA);cv2.putText(I,a,(8,22),0,.6,(0,255,0),2);V.append(I)
while len(V)%c: V.append(np.zeros_like(V[0]))
cv2.imwrite('o/m.jpg',np.vstack([np.hstack(V[i:i+c]) for i in range(0,len(V),c)]))
