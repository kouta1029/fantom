"""試し描きを並べて見る: python3 prev.py 出力.png 名前,.."""
import sys;from comp import *
I=[]
for k in sys.argv[2].split(','):
    p=sorted(glob.glob(f'r_t/{k}_*.exr'));
    if not p: print('なし',k);continue
    a=rdm(p[-1])[0];a=cv2.resize(a,(480,270));m=np.clip(1-np.exp(-a*1.4),0,1)**.45 if False else (np.clip(1-np.exp(-a*1.4),0,1)**(1/1.6));m=(m*255).astype(np.uint8)[...,::-1].copy();cv2.putText(m,k,(8,26),0,.8,(60,255,255),2);I.append(m)
while len(I)%4: I.append(I[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
