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
[6.5, 570,28,-105, 0,0,-90, -6,21],
[8.0, 372,64,-222, 30,150,-50,-7,20],
[9.5, 305,108,-385,40,150,-130,-4,20],
[11,  165,158,-610,120,160,-420,3,19],
[12.5,140,215,-1020,150,170,-560,7,19],
[14.5,135,300,-1830,150,170,-580,9,19],
[16.5,140,385,-2740,190,160,-500,6,19],
[18,  175,441,-3290,470,50,-240,3,20],
[19.3,300,460,-3425,735,40,-75,1,21],
[20.5,455,468,-3488,735,40,2,0,21],
[22,  545,472,-3500,735,40,12,0,21],
[26,  568,473.6,-3500,735,40,12,0,21],[27,572,474,-3500,735,40,12,0,21]],float)
def _sp(t):
    T=K[:,0];Y=K[:,1:];i=int(np.clip(np.searchsorted(T,t,'right')-1,0,len(T)-2));h=np.diff(T);D=np.diff(Y,axis=0)/h[:,None]
    def m(j):
        if j in(0,len(T)-1):return D[0 if j==0 else -1]
        a,b=D[j-1],D[j];w1,w2=2*h[j]+h[j-1],h[j]+2*h[j-1];r=np.zeros_like(a);k=a*b>0;r[k]=(w1+w2)/(w1/a[k]+w2/b[k]);return r
    u=(t-T[i])/h[i];return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*h[i]*m(i)+(-2*u**3+3*u*u)*Y[i+1]+(u**3-u*u)*h[i]*m(i+1)
TT=np.arange(-1,27,1/96);_P=np.array([_sp(t) for t in TT]);k_=np.exp(-.5*(np.arange(-40,41)/15.)**2);k_/=k_.sum();_S=np.stack([np.convolve(np.pad(c,40,'edge'),k_,'valid') for c in _P.T],1)
def cam(t):
    r,a,z,lr,la,lz,roll,lens=[float(np.interp(t,TT,_S[:,j])) for j in range(8)];a=math.radians(a);b=a+math.radians(la);p=(r*math.cos(a),r*math.sin(a),z);return p,(lr*math.cos(b),lr*math.sin(b),z+lz),math.radians(roll),lens
def dusk(t):return (900-t*7,0,5.2+t*.35),(-3000,60,40),0.,26
def depth(t):                               # 深度計の値
    if t>=22:return 3500
    z=-cam(t)[0][2];return int(round(min(3500,max(0,z)*3500/max(1,-cam(22)[0][2]))))
if __name__=='__main__':
    m=1e9
    for t in np.arange(0,26,1/24):
        p=cam(t)[0];s=math.dist(p,(0,0,-262))
        if s<275:print('球に近い',round(t,2),round(s))
        if p[2]<-520:
            u=(p[2]+519)/-3041;
            for du in np.arange(-.12,.12,.002):
                q=u+du
                if 0<=q<=1:a=.6+16*math.pi*q;m=min(m,(math.dist(p,(300*math.cos(a),300*math.sin(a),-519-3041*q)),t))if isinstance(m,tuple) else (math.dist(p,(300*math.cos(a),300*math.sin(a),-519-3041*q)),t)
    print('らせんとの最短',m);print([depth(t) for t in range(0,27)])
