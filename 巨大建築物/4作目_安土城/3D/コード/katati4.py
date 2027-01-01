import sys,time
from shots5 import *
import shots,shots5
for a in sys.argv[1:]:
    k,st,n=a.split(':');t=time.time()
    for f in range(4,int(n),int(st)):
        s=reset();M.clear();BX.clear();mats();random.seed(1)
        try: shots.build(k,f,s)
        except Exception as e: print(k,f,repr(e)[:200])
    print(k,round(time.time()-t),flush=True)
