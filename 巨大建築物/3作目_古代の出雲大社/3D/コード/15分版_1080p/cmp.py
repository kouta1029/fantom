"""1080pのコマを縮めて、前の720pのコマと照らし合わせる。 cmp.py izN i m [ids]"""
import sys,os,time; sys.path.insert(0,'/root/hd'); d=sys.argv[1]; i,m=int(sys.argv[2]),int(sys.argv[3]); ids=sys.argv[4:]
import numpy as np,cv2 as C,shim,traceback; from fixes import FIX
OLD=d in('iz','iz1','iz2'); M=shim.load_old(d) if OLD else shim.load(d,FIX)
if not OLD: import edl
os.makedirs(f'/root/hd/c/{d}',exist_ok=True)
V=None
def ref(n):
    global V
    p=f'/root/{d}/f/{n:04d}.jpg'
    if os.path.exists(p): return C.imread(p)
    if V is None: V=C.VideoCapture(f'/root/{d}/o/t.mp4')
    V.set(C.CAP_PROP_POS_FRAMES,n); return V.read()[1]
J=[]
if OLD: J=[('-','-','-',int(x)) for x in ids]
else:
  for l,s in[(l,s) for l in edl.L for s in l['sh']]:
        n=s['f1']-s['f0']
        if ids and l['id'] not in ids: continue
        for q in ((.5,.93) if n>30 else (.6,)): J.append((l['id'],s['k'],s['d'],l['f0']+s['f0']+int(n*q)))
for id_,k,sd,n in J[i::m]:
    if k=='J': continue
    t=time.time()
    try: f=M.frame(n)
    except Exception as e: print('ERR',id_,sd,n,repr(e)[:200],traceback.format_exc().strip().split('\n')[-3][-120:],flush=True); continue
    a=C.resize(f,(1280,720),interpolation=C.INTER_AREA)[...,::-1]; b=ref(n); b=np.zeros((720,1280,3),np.uint8) if b is None else b; g=lambda x:C.GaussianBlur(x.astype(np.float32),(0,0),2.5); e=np.abs(g(a)-g(b)).max(-1)
    print(f"{'##' if np.percentile(e,99.5)>14 or e.mean()>2.5 else 'ok'} {id_} {k} {sd} {n} 平均{e.mean():.2f} 上位{np.percentile(e,99.5):.0f} 最大{e.max():.0f} {time.time()-t:.1f}s",flush=True)
    C.imwrite(f'/root/hd/c/{d}/{n:04d}.jpg',np.hstack([b,a])); 
