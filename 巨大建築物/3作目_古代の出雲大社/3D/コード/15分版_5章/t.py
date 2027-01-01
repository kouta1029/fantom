import sys; sys.path[:0]=['/root/iz5','/root/iz3']
from look3 import *
a=[]
for p in sys.argv[1:]: I,al,Z=load(f'/root/iz10/o/{p}.exr'); a.append(film(cv2.resize(I,(640,360)),0,exp=.48,bloom=.22,con=1.18,sat=1.15,vig=.30))
while len(a)%3: a.append(a[0]*0)
cv2.imwrite('/root/iz10/o/t.jpg',np.vstack([np.hstack(a[i:i+3]) for i in range(0,len(a),3)])[...,::-1])
