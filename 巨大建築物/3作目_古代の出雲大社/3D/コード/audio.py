"""冒頭39秒の音。すべて計算で作る。声の置き場所: 0-2 は 22.68秒、0-3 は 29.88秒から"""
import numpy as np,wave,os,sys
from scipy.signal import fftconvolve
SR=48000; TT=39.; L=int(TT*SR); t=np.arange(L)/SR; R=np.random.default_rng; AT={'0-2':22.68,'0-3':29.88}; HIT=35.6
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.; m=int(len(a)*SR/w.getframerate()); F=np.fft.rfft(a); G=np.zeros(m//2+1,complex); q=min(len(F),len(G)); G[:q]=F[:q]; return np.fft.irfft(G,m)*m/len(a)
def band(lo,hi,seed,pink=1.,n=L):
    F=np.fft.rfft(R(seed).normal(0,1,n)); f=np.fft.rfftfreq(n,1/SR); x=np.fft.irfft(F/np.sqrt(1+(f/hi)**6)*(f/lo)**2/(1+(f/lo)**2)/np.maximum(f,20)**(pink/2),n); return x/x.std()
def env(*p): x,y=zip(*p); return 10**(np.interp(t,x,y)/20)
def slow(seed,T):  # ゆっくりした強弱
    k=int(TT/T)+3; v=R(seed).uniform(0,1,k); x=t/T; i=x.astype(int); u=x-i; u=u*u*(3-2*u); return v[i]*(1-u)+v[i+1]*u
def put(O,x,a,g=0.,p=.5):
    o=int(a*SR); x=x[:max(0,L-o)]*10**(g/20); O[0,o:o+len(x)]+=x*np.sqrt(2*(1-p)); O[1,o:o+len(x)]+=x*np.sqrt(2*p)
O=np.zeros((2,L)); D=np.zeros((2,L))
# 風: 低いうなりと、杉の葉のざわめき
for s in(0,1):
    g=.45+.75*slow(3+s,3.1)*slow(5,5.3); O[s]+=band(90,420,10+s,1.2)*g*env((0,-60),(.8,-36),(6,-35),(14,-32),(16,-27),(22,-26),(29,-28),(29.6,-37),(39,-38))
    g=.25+1.1*slow(7+s,2.3)*slow(9,4.1); O[s]+=band(1500,5200,20+s,.7)*g*env((0,-70),(1.5,-46),(8,-44),(14.6,-40),(15.4,-34),(22,-35),(29,-37),(29.8,-60),(39,-64))
# 足音: 厚い板を踏む。拍はカメラの上下と同じ
_w=np.cumsum(1-ss(10.045,10.645,t)+ss(11.65,12.35,t))/SR*1.45; r=R(4); steps=[float(np.interp(n,_w,t)) for n in range(1,int(_w[-1]))]; steps=[a for a in steps if a<19.4]
for i,a in enumerate(steps):
    n=int(.55*SR); q=np.arange(n)/SR; x=0; f0=r.uniform(74,96)
    for m,(k,d,h) in enumerate(((1,15,1.),(2.62,24,.55),(4.9,38,.30),(8.1,60,.16),(13.3,95,.07))): x=x+h*np.sin(2*np.pi*f0*k*r.uniform(.97,1.03)*q+r.uniform(0,.6))*np.exp(-q*d)
    x*=np.minimum(1,q*700); e=R(100+i).normal(0,1,n); e=np.convolve(e,np.ones(9)/9,'same'); x+=e*(np.exp(-q*70)*.35+.10*np.exp(-((q-.10)/.035)**2)); toe=int(r.uniform(.07,.11)*SR); y=x.copy(); y[toe:]+=.38*x[:-toe]
    fade=1-ss(17.6,19.4,np.array(a)); put(D,y,max(0,a-.012+r.normal(0,.014)),-15+r.normal(0,1.7)+20*np.log10(fade+1e-4)*.6,.5+(.07 if i%2 else -.07))
# 板のきしみ
def creak(T,f0,f1,seed):
    n=int(T*SR); q=np.arange(n)/SR; rr=R(seed); f=f0+(f1-f0)*(q/T)**1.4+8*np.sin(q*21+seed); ph=np.cumsum(f*(1+.05*band(2,14,seed,0,n)))/SR; pulse=np.exp(-((ph%1)*9)); pulse-=pulse.mean(); y=0
    for fr,bw in((420,60),(910,90),(1530,140),(2400,220)): k=np.arange(int(.05*SR))/SR; y=y+fftconvolve(pulse,np.sin(2*np.pi*fr*k)*np.exp(-k*bw*3.1),'full')[:n]
    y*=np.sin(np.pi*np.clip(q/T,0,1))**.8; return y/np.abs(y).max()
for a,T,f0,f1,g,p in((2.1,.42,46,88,-31,.4),(4.95,.30,70,52,-34,.6),(8.3,.5,38,74,-31,.62),(10.75,.75,30,44,-30,.45),(13.5,.36,62,95,-33,.35),(16.3,.45,40,60,-34,.6)): put(D,creak(T,f0,f1,int(a*10)),a,g,p)
# 立ち止まって、ひと息
for a,T,lo,hi,g in((10.72,.62,900,3600,-38),(11.42,.85,350,1700,-35)): n=int(T*SR); q=np.arange(n)/n; put(D,band(lo,hi,int(a*7),.5,n)*np.sin(np.pi*q**.7)**2,a,g)
# 森の響き
k=int(1.5*SR); q=np.arange(k)/SR
for s in(0,1): h=R(60+s).normal(0,1,k)*np.exp(-q*4.6)*np.minimum(1,q*60); h=np.convolve(h,np.ones(14)/14,'same'); h/=np.sqrt((h**2).sum()); O[s]+=D[s]+.20*fftconvolve(D.mean(0),h)[:L]
# 低い持続音と、朝の光の和音
r=R(8)
def chord(c0,c1,a,b,ms,g):
    e=ss(c0,c0+a,t)*(1-ss(c1-b,c1,t)); B=np.zeros((2,L))
    for j,m in enumerate(ms):
        f=440*2**((m-69)/12)
        for s in(0,1):
            for d in(-.16,.12):
                ph=r.uniform(0,6.28)
                for h,hg in((1,1),(2,.30),(3,.12),(4,.05)): B[s]+=(1,.8,.5,.34,.18)[j]*hg*np.sin(2*np.pi*(f*h+d*(1+.4*s))*t+ph*h)
    B/=B[:,int((c0+a)*SR):int((c1-b)*SR)].std(); O[:]+=B*e*10**(g/20)
chord(12.5,23.2,7.5,1.6,(26,33,38,45,50),-31); chord(21.9,29.35,1.8,.45,(38,45,50,57,64),-26.5); chord(31.5,39.4,5.,.3,(26,38,45),-35)
# 太鼓をひとつ、題名と同時に
n=int(3.4*SR); q=np.arange(n)/SR; x=np.sin(2*np.pi*(52*q+30*(1-np.exp(-q*22))/22*1.6))*np.exp(-q*1.75)+.42*np.sin(2*np.pi*(83*q))*np.exp(-q*4.2)+.20*np.sin(2*np.pi*131*q)*np.exp(-q*8); x=x*np.minimum(1,q*900)+np.convolve(R(77).normal(0,1,n),np.ones(24)/24,'same')*np.exp(-q*55)*1.5; put(O,x,HIT,-12)
h=R(78).normal(0,1,int(2.4*SR)); qq=np.arange(len(h))/SR; h=np.convolve(h*np.exp(-qq*2.6),np.ones(60)/60,'same'); h/=np.sqrt((h**2).sum()); X=np.zeros((2,L)); put(X,x,HIT,-12); O+=.22*fftconvolve(X[0],h)[:L]
vo=np.zeros(L); d=sys.argv[1] if len(sys.argv)>1 else ''
for k_,a in AT.items():
    p=f'{d}/{k_}.wav'
    if d and os.path.exists(p): x=rd(p); o=int(a*SR); vo[o:o+len(x)]+=x[:L-o]
if vo.any(): vr=np.sqrt(np.mean(vo[np.abs(vo)>.01]**2)); vo*=10**(-20/20)/vr
duck=1-.35*np.maximum(ss(22.5,22.8,t)*(1-ss(27.7,28.3,t)),ss(29.8,30.1,t)*(1-ss(34.6,35.2,t)))*(vo.any())
M=O*duck*1.12+vo; k=int(.35*SR); M[:,-k:]*=np.linspace(1,0,k); M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.25*np.tanh((np.abs(M)-.7)/.25)),M)
print('peak',abs(M).max(),'声',vo.any(),'歩数',len(steps)); 
for a in range(0,39,3): print(a,round(20*np.log10(M[:,a*SR:(a+3)*SR].std()+1e-9),1),end=' | ')
w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1).T*32767).astype('<i2').tobytes()); w.close()
