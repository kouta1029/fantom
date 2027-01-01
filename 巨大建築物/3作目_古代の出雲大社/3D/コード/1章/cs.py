import comp1,sys,cv2,numpy as np
v=[comp1.frame(int(n))[...,::-1] for n in sys.argv[1:]]; v+=[v[0]*0]*(len(v)%2); cv2.imwrite('o/s.jpg',np.vstack([np.hstack(v[i:i+2]) for i in range(0,len(v),2)]))
