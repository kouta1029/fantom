"""炎を計算して合成する。 fire.py 種類(b/c/a) 層のフォルダ 計算の幅 コマ数"""
import sys,json;sys.path.insert(0,'/root/w/code')
from see import *
from flame import *
import cv2
k,dr,W,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);H=W*9//16
J=json.load(open(f'{dr}/{k}_pts.json'));P=J['P'];h=J['h']*H;zn=min(p[2] for p in P);r=np.random.default_rng(5)
u=h/(.45*720)   # 建物の画面上の大きさ
f1=Fire(W,H,2,buoy=.95*max(.6,u),cool=.060/max(.55,u),conf=.10);f2=Fire(W,H,9,buoy=1.15*max(.6,u),cool=.021/max(.55,u),conf=.07)
X,Y=f1.X,f1.Y;q0=r.random(len(P));am=r.random((len(P),2))*6.28;n1=f1.noise(9);n2=f1.noise(6)
emb=np.zeros((0,6),F)
for t in range(N):
    a=np.zeros((H,W),F);b=np.zeros((H,W),F)
    for i,(x,y,z,g,kd) in enumerate(P):
        if q0[i]<.15: continue
        fl=.72+.28*np.sin(t*.31+am[i,0])*np.sin(t*.13+am[i,1]);s=zn/z*u*(.7+.8*q0[i]);rx,ry=s*((15 if g<3 else 11) if kd==0 else 17),s*((19 if g<3 else 14) if kd==0 else 13);cx,cy=x*W,y*H
        x0,x1,y0,y1=int(max(0,cx-3*rx)),int(min(W,cx+3*rx)),int(max(0,cy-3*ry)),int(min(H,cy+3*ry))
        if x1<=x0 or y1<=y0: continue
        xx,yy=X[y0:y1,x0:x1],Y[y0:y1,x0:x1];G=fl*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))*np.clip(.75+.6*np.roll(n1,-t*7,0)[y0:y1,x0:x1]+.4*np.roll(n2,-t*5,0)[y0:y1,x0:x1],0,1.35)
        if (kd==0 and q0[i]>.5) or (kd==1 and q0[i]>.72): a[y0:y1,x0:x1]=np.maximum(a[y0:y1,x0:x1],G*.85)
        b[y0:y1,x0:x1]=np.maximum(b[y0:y1,x0:x1],G*1.1)
    for _ in range(2): f1.step(a,.75);f2.step(b,.75)
np.savez_compressed(f'{dr}/{k}_fire.npz',T1=f1.T,S1=f1.S,T2=f2.T,S2=f2.S)
