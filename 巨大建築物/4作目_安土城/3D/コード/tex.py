"""机の文書に貼る紙の絵。日本の文書3種と、異国の筆記（どちらも読めない、雰囲気だけの字）"""
from comp import *
import os
os.makedirs('tx',exist_ok=True)
def save(n,I): cv2.imwrite(f'tx/{n}.png',(np.clip(I,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1])
if __name__=='__main__':
    p,_=paper();p=cv2.resize(p,(1900,1200))
    save('ja0',p*1.35);save('ja1',p[::-1,::-1][:, :]*0+cv2.flip(cv2.flip(p,1),1)[:, ::1]*np.array([1.5,1.5,1.55],F));save('ja2',np.roll(p,740,1)*np.array([1.30,1.22,1.10],F))
    w,h=1500,1900;r=np.random.default_rng(8);c=np.array([.62,.50,.33],F)*(.78+.32*fbm(4,7,9,w,h)+cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(F),(0,0),1.2)*.04)[...,None];m=np.zeros((h,w),np.uint8)
    for l in range(24):
        y0=190+l*66;x=170+(60 if l%7==0 else 0)+r.uniform(-8,8);xe=w-150-r.uniform(0,90)
        while x<xe:
            n=int(r.integers(2,9));pts=[];x1=x
            for q in range(n):
                up=r.choice([1.,1.,1.,2.4,-1.8],p=[.3,.3,.18,.14,.08]);wd=r.uniform(13,21)
                for t in np.linspace(0,6.283,13): pts.append((x1+wd*t/6.283+4*np.sin(t)+ (3.*max(up,0) if t<3 else 0)*np.sin(t),y0-11*up*np.sin(t/2)**2*(1 if up>0 else 1)+3*np.sin(t*2)))
                x1+=wd
            pts=(np.array(pts)*8).astype(np.int32)
            for i in range(len(pts)-1): dy=pts[i+1][1]-pts[i][1];cv2.line(m,tuple(map(int,pts[i])),tuple(map(int,pts[i+1])),255,3 if dy>8 else 2,cv2.LINE_AA,3)
            x=x1+r.uniform(14,24)
    k=cv2.GaussianBlur(m.astype(F)/255,(0,0),.8)*(.55+.6*fbm(5,30,40,w,h));save('la',c*1.35*(1-.9*np.clip(k,0,1)[...,None]));np.save('tx/la_ink.npy',(np.clip(k,0,1)*255).astype(np.uint8))
