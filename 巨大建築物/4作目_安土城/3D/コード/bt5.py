import sys,time,traceback
import shots1,shots2,shots3,shots4,shots5,shots
from shots5 import *
for k in sys.argv[1].split(','):
    s=reset();M.clear();BX.clear();mats();random.seed(1);t=time.time()
    try: shots.build(k,20,s);flush();print(k,'ok',round(time.time()-t,1),flush=True)
    except Exception: print(k);traceback.print_exc(limit=-2)
