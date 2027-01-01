"""古い章のコマを全部、720p版と比べる"""
import cv2,sys,os,numpy as np
d=sys.argv[1]; st=int(sys.argv[2]); r=[]; P=None
for f in sorted(os.listdir(f'/root/hd/{d}/f'))[::st]:
    if len(f)!=8: continue
    p=f'/root/{d}/f/{f}'
    if not os.path.exists(p): print('なし',f); continue
    a=cv2.resize(cv2.imread(f'/root/hd/{d}/f/{f}',0),(320,180),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.imread(p,0),(320,180),interpolation=cv2.INTER_AREA); r.append((float(np.abs(a.astype(int)-b).mean()),f[:4]))
r.sort(reverse=True); print(d,len(r),'平均',round(np.mean([x for x,_ in r]),2),'上位',[(round(x,1),n) for x,n in r[:10]])
