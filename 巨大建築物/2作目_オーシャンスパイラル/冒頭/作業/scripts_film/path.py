import numpy as np,math
# 時刻, 半径, 角度(度), 高さ, 見る先: 半径, 角度の差, 高さの差, 傾き(度), 焦点距離
K=np.array([
[-1,  985,0,7.5,   0,0,-60,   0,24],
[0,   960,0,6.2,   0,0,-60,   0,24],
[1.4, 925,0,4.6,   0,0,-90,   1,24],
[2.4, 902,0,2.6,   0,0,-330,  2,24],
[3.0, 888,0,-.2,   0,0,-620,  2,24],
[3.6, 868,1,-8,    0,0,-330,  1,24],
[5.0, 780,7,-30,   0,0,-110, -3,23],
[6.4, 585,25,-92,  45,125,-62, -3,26],
[8.0, 352,50,-200, 95,130,-34,-5,25],
[9.6, 316,71,-352,80,140,-90,-4,23],
[11.2,178,112,-600,110,155,-400,3,20],
[12.7,150,160,-1010,150,170,-560,7,19],
[14.5,172,228,-1800,120,165,-560,10,19],
[16.5,140,298,-2740,190,160,-500,6,19],
[18,  175,351,-3290,470,50,-240,3,20],
[19.3,300,370,-3425,735,40,-75,1,21],
[20.5,455,378,-3488,735,40,2,0,21],
[22,  545,382,-3500,735,40,12,0,21],
[26,  568,383.6,-3500,735,40,12,0,21],[27,572,384,-3500,735,40,12,0,21]],float)
def _sp(t):
    T=K[:,0];Y=K[:,1:];i=int(np.clip(np.searchsorted(T,t,'right')-1,0,len(T)-2));h=np.diff(T);D=np.diff(Y,axis=0)/h[:,None]
    def m(j):
        if j in(0,len(T)-1):return D[0 if j==0 else -1]
        a,b=D[j-1],D[j];w1,w2=2*h[j]+h[j-1],h[j]+2*h[j-1];r=np.zeros_like(a);k=a*b>0;r[k]=(w1+w2)/(w1/a[k]+w2/b[k]);return r
    u=(t-T[i])/h[i];return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*h[i]*m(i)+(-2*u**3+3*u*u)*Y[i+1]+(u**3-u*u)*h[i]*m(i+1)
TT=np.arange(-1,27,1/96);_P=np.array([_sp(t) for t in TT]);k_=np.exp(-.5*(np.arange(-40,41)/15.)**2);k_/=k_.sum();_S=np.stack([np.convolve(np.pad(c,40,'edge'),k_,'valid') for c in _P.T],1)
GA=math.radians(68.);GZ=-274.;GR=math.sqrt(250.**2-(GZ+262.)**2)+13.;GAL=(GR*math.cos(GA),GR*math.sin(GA),GZ)      # 人のいる展望室(殻のすぐ内側)
def cam(t):
    r,a,z,lr,la,lz,roll,lens=[float(np.interp(t,TT,_S[:,j])) for j in range(8)];a=math.radians(a);b=a+math.radians(la);p=(r*math.cos(a),r*math.sin(a),z);q=[lr*math.cos(b),lr*math.sin(b),z+lz];D=math.dist(p,q);w=.62*math.exp(-((t-8.95)/.62)**2);q=[q[i]*(1-w)+GAL[i]*w for i in range(3)];D=math.dist(p,q);sh=lambda k:.55*math.sin(t*2.1*k+k)+.30*math.sin(t*4.7*k+2*k)+.15*math.sin(t*9.3*k+k*5)   # 重いカメラの、わずかな揺れ
    q[0]+=D*.0042*sh(1.);q[1]+=D*.0042*sh(1.13);q[2]+=D*.0038*sh(.91);return p,tuple(q),math.radians(roll+.35*sh(.77)),lens+6*w
def _ax(t):
    p,q,_,_=cam(t);p=np.array(p);d=np.array(q)-p;d/=np.linalg.norm(d);r=np.cross(d,(0,0,1.));r/=np.linalg.norm(r);return p,d,r,np.cross(r,d)
TP=12.95                                   # らせんの中で潜水艇とすれ違う時刻
def sub(t):                               # 潜水艇: 位置と向き。前半は並んで進み、後半は下から上がってくる
    p,d,r,u=_ax(t)
    if t<11.4:
        T=[5,6.2,7.4,8.6,9.6,11];x=float(np.interp(t,T,[80,60,36,-20,-85,-190]));z=float(np.interp(t,T,[185,150,112,98,110,150]));y=float(np.interp(t,T,[-20,-26,-18,14,24,30]));return p+d*z+r*x+u*y,-r*.93+d*.36-u*.06
    z=(TP-t)*190;return p+d*z+r*(19+z*.05)+u*(9-z*.03),-d*.90-r*.30+u*.30
def _fish():                              # 魚の群れ: 展望室の左上、殻のすぐ外
    p,d,r,u=_ax(8.75);g=np.array(GAL)-p;D=np.linalg.norm(g);g/=D;return p+g*D*.74-r*11+u*8
FISH=_fish()
def dusk(t):return (900-t*7,0,5.2+t*.35),(-3000,60,40),0.,26
def depth(t):                               # 深度計の値
    if t>=22:return 3500
    z=-cam(t)[0][2];return int(round(min(3500,max(0,z)*3500/max(1,-cam(22)[0][2]))))
def tube(u):
    a=.6+16*math.pi*u;w=u*8;return (300*min(1,.24+w*2.6) if w<.3 else 300)*np.array([math.cos(a),math.sin(a),0])+np.array([0,0,-519-3041*u])
_TU=None
def near(t):                                # いちばん近いらせんの管までの距離
    global _TU
    if _TU is None:_TU=np.array([tube(u) for u in np.linspace(0,.35,12000)])
    return float(np.linalg.norm(_TU-np.array(cam(t)[0]),axis=1).min())
if __name__=='__main__':
    TU=np.array([tube(u) for u in np.linspace(0,1,16000)]);last=-1
    for t in np.arange(0,26,1/24):
        p=np.array(cam(t)[0]);s=np.linalg.norm(p-(0,0,-262));m=np.linalg.norm(TU-p,axis=1).min();v=np.linalg.norm(np.array(cam(t+1/24)[0])-p)*24
        if s<285:print('球に近い',round(t,2),round(s))
        if m<75:print('管に近い',round(t,2),round(m),p.round())
        assert depth(t)>=last,t;last=depth(t)
        if abs(t*2-round(t*2))<.01:print(round(t,1),p.round(),'深度',depth(t),'速さ',round(v),'展望室まで',round(math.dist(p,GAL)))
