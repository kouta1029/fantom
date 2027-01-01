import time;t=time.time()
import shots;from shots import *
shots.THR=2;s=reset();M.clear();mats();t1=time.time();build('8a',4,s);flush();print('組み立て',time.time()-t1,len(D.objects),'物')
