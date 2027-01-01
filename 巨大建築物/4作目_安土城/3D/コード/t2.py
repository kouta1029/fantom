import sys
from castle import *
s=reset();mats();tenshu();flush();mesh('g',[(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[(0,1,2,3)],'ground');world((.12,.25,.5),(.75,.65,.5),.7);light('sun','SUN',(0,0,50),4,(1,.8,.55),.01,target=(40,55,-35))
s.render.threads_mode='FIXED';s.render.threads=2
if sys.argv[1]=='a': camera((-50,-74,9),(0,0,27),29)
else: camera((8,-85,75),(0,0,28),40)
shoot(f'o/t2{sys.argv[1]}.png',800,640,24,False)
