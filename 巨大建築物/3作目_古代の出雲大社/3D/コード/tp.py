import comp,numpy as np,json,cv2,sys,os
z=np.load('art.npz'); P=json.load(open('ink.json')); L=comp.warp.load(697)[0] if os.path.exists('k/0697.exr') else np.full((720,1280,3),.45,np.float32)
v=[comp.part3(n,L,(z['ink'],z['wash']),P)[...,::-1] for n in map(int,sys.argv[1:])]
cv2.imwrite('o/s.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
