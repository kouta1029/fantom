import cv2,numpy as np
from flame import *
from comp import bl,grade,W,H,Emb
def big(seed,n0,n,w=800,h=760,cool=.0165,ys=1.5):
    """画面を埋める火の壁。計算の下の方は写さず、縦に引きのばす"""
    q=Fire(w,h,seed,buoy=.80,cool=cool,conf=.16);a,b,c=q.noise(46),q.noise(16),q.noise(6);s=np.clip((q.Y-(h-150))/60,0,1).astype(F)
    for i in range(n0+n):
        m=np.clip(.62+.55*np.roll(a,(i*3,-i*6),(1,0))+.55*np.roll(b,-i*9,0)+.45*np.roll(c,-i*12,0),0,1.3)*s
        for _ in range(2): q.step(m,.9)
        q.v-=.5*np.clip(q.T,0,1);q.u*=.965
        if i>=n0: yield q.T[int(h*.12):h-120],q.S
def frame(T): return cv2.GaussianBlur(cv2.resize(T,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),.7)
if __name__=='__main__':
    I=[]
    for i,(t,s) in enumerate(big(5,70,45)):
        if i in(0,15,30,44): C=color(np.clip(frame(t),0,2)**1.5);I.append(grade(C*.52+bl(C,60,8)*.13+np.array([.03,.008,.002],F),i,1.,.2))
    I=[(cv2.resize(x,(960,540))*255).astype(np.uint8)[...,::-1] for x in I];cv2.imwrite('o/B.png',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]))
