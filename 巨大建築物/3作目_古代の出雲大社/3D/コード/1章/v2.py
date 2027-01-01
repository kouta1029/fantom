import sys; from view import *
v=[cv2.resize(film(rd(p),0)[...,::-1],(960,540)) for p in sys.argv[1:]]; v+=[v[0]*0]*(len(v)%2)
cv2.imwrite('o/s.jpg',np.vstack([np.hstack(v[i:i+2]) for i in range(0,len(v),2)]))
