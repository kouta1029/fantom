import sys,json; sys.path[:0]=['/root/iz10']; import comp10 as C; from comp10 import *
r=[]
for p in sys.argv[1:]:
    I,al,Z=LK.load(f'o/{p}.exr'); k=p[0]; h,w=al.shape
    if k in 'WV': im=LK.seafog((I*(1.25 if k=='V' else 1.),al,Z*(.42 if k=='W' else .62)),0,1.)
    elif k=='U': im=LK.dawn((I,al,Z),0,1.)
    else: M,l=json.load(open(f'o/{p}.json')); im=film(yuhi(np.array(M),l,h,w,1.,I,Z,al,k,1.25,.8 if k=='N' else 1.),0,exp=.12,bloom=.30,con=1.16,sat=1.04,vig=.32)
    r.append(cv2.resize(np.asarray(im,np.float32),(640,360)))
while len(r)%3: r.append(r[0]*0)
cv2.imwrite('o/t.jpg',np.vstack([np.hstack(r[i:i+3]) for i in range(0,len(r),3)])[...,::-1])
