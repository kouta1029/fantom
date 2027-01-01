import sys;sys.path.insert(0,'/home/claude/w')
from castle import *
import time
s=reset();mats();a=time.time();tenshu();print('build',time.time()-a,sum(len(o.data.polygons) for o in D.objects if o.type=='MESH'))
mesh('g',[(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[(0,1,2,3)],'ground')
world((.12,.25,.5),(.75,.65,.5),.7);light('sun','SUN',(0,0,50),4,(1,.8,.55),.01,target=(40,55,15) )
camera((-38,-62,9),(0,0,25),30)
shoot('/home/claude/w/o/t1.png',960,720,24,False);print(time.time()-a)
