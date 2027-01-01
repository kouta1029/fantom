"""2章の音。すべて計算で作る。声の置き場所は plan.py から。 audio1.py [声のフォルダ]"""
import numpy as np,wave,os,sys
from scipy.signal import fftconvolve
from plan import *
SR=48000; TT=END/24; L=int(TT*SR); t=np.arange(L)/SR; R=np.random.default_rng; C0={k:a/24 for k,(a,b) in CUT.items()}; C1={k:b/24 for k,(a,b) in CUT.items()}
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.; m=int(len(a)*SR/w.getframerate()); F=np.fft.rfft(a); G=np.zeros(m//2+1,complex); q=min(len(F),len(G)); G[:q]=F[:q]; return np.fft.irfft(G,m)*m/len(a)
def band(lo,hi,seed,pink=1.,n=L):
    F=np.fft.rfft(R(seed).normal(0,1,n)); f=np.fft.rfftfreq(n,1/SR); x=np.fft.irfft(F/np.sqrt(1+(f/hi)**6)*(f/lo)**2/(1+(f/lo)**2)/np.maximum(f,20)**(pink/2),n); return x/x.std()
def env(*p): x,y=zip(*p); return 10**(np.interp(t,x,y)/20)
def slow(seed,T): k=int(TT/T)+3; v=R(seed).uniform(0,1,k); x=t/T; i=x.astype(int); u=x-i; u=u*u*(3-2*u); return v[i]*(1-u)+v[i+1]*u
O=np.zeros((2,L)); D=np.zeros((2,L))
def put(X,x,a,g=0.,p=.5): o=int(a*SR); x=x[:max(0,L-o)]*10**(g/20); X[0,o:o+len(x)]+=x*np.sqrt(2*(1-p)); X[1,o:o+len(x)]+=x*np.sqrt(2*p)
def bird(seed,kind):
    r=R(seed); y=[]
    for j in range(r.integers(2,6)):
        d=r.uniform(.05,.13); n=int(d*SR); q=np.arange(n)/n; f0=r.uniform(3300,5200) if kind else r.uniform(2300,3300); f=f0*(1+(.22*np.sin(np.pi*q) if j%2 else -.25*q))+90*np.sin(q*40); y+=[np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q)**1.3*r.uniform(.5,1),np.zeros(int(r.uniform(.03,.12)*SR))]
    return np.concatenate(y)
C=lambda i:C0[f'2-{i}']; E_=lambda i:C1[f'2-{i}']; H0,H1=C(4)+4.45,C(4)+6.40
def on(a,b,f=.25): return ss(a-f/2,a+f/2,t)*(1-ss(b-f/2,b+f/2,t))
out=on(-1,E_(3))*(1-.35*on(C(2),E_(2)))+.55*on(C(4),E_(4))+on(C(6),E_(6))+1.15*on(C(8),E_(8)); under=on(C(9),E_(9))+on(C(11),TT+1)
for s in(0,1): O[s]+=band(120,700,10+s,1.1)*(.5+.7*slow(3+s,3.3))*10**(-38/20)*out; O[s]+=band(1600,5200,20+s,.7)*(.3+1.*slow(7+s,2.6)*slow(9,4.7))*10**(-45/20)*out; O[s]+=band(50,300,30+s,1.)*under*10**(-38/20)
r=R(12)
for c_,dens,lv in((1,1.6,-36),(2,3.2,-41),(3,2.2,-40),(6,1.8,-38),(8,1.8,-37)):
    a=C(c_)+r.uniform(.3,1.2)
    while a<E_(c_)-1.: put(D,bird(int(a*10),int(a*3)%3),a,lv+r.uniform(-4,3),r.uniform(.1,.9)); a+=r.uniform(.4,1.6)*dens
# しずく: 落ちた泡の、上がる短い音
def drop(seed):
    r=R(seed); n=int(.32*SR); q=np.arange(n)/SR; f0=r.uniform(620,1250); y=np.sin(2*np.pi*np.cumsum(f0*(1+.55*(1-np.exp(-q*22))))/SR)*np.exp(-q*r.uniform(17,28))*np.minimum(1,q*900); y[:int(.004*SR)]+=r.normal(0,.25,int(.004*SR)); m=int(r.uniform(.05,.09)*SR); y[m:]+=.35*np.sin(2*np.pi*np.cumsum(f0*1.5*(1+.4*(1-np.exp(-q[:n-m]*30))))/SR)*np.exp(-q[:n-m]*34); return y
W_=np.zeros((2,L))
for c_,st,lv in((1,1.35,-27),(3,2.6,-31),(4,1.5,-29),(9,.62,-26),(11,2.1,-29)):
    a=C(c_)+.35
    while a<E_(c_)-.4: put(W_,drop(int(a*37)),a,lv+r.uniform(-4,2),r.uniform(.15,.85)); a+=st*r.uniform(.5,1.5)
# 水が満ちる: 小さな泡をたくさん
a=C(9)
while a<E_(9)-.15:
    n=int(r.uniform(.02,.07)*SR); q=np.arange(n)/SR; f0=np.exp(r.uniform(np.log(380),np.log(1900))); put(W_,np.sin(2*np.pi*np.cumsum(f0*(1+q*r.uniform(2,7)))/SR)*np.sin(np.pi*np.arange(n)/n)**1.5,a,r.uniform(-46,-36)+3*np.sin((a-C(9))*2.),r.uniform(.1,.9)); a+=r.exponential(.011)
import subprocess,glob
def ogg(p):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float); return x/np.sqrt((x**2).mean())
GRV=[ogg(p) for p in sorted(glob.glob('g/default_gravel_d*.ogg'))]
def rs(x,r): return np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x)
FX=np.zeros((2,L))
def crumb(a,g,p,lo=.5,hi=.95):
    x=GRV[r.integers(0,5)]; m=int(r.uniform(.012,.05)*SR); i=r.integers(0,int(.2*SR)); y=rs(x[i:i+m*2],r.uniform(lo,hi))[:m]; put(FX,y*np.hanning(len(y))**.6,a,g,p)
# 刷毛: keys2.py の動きと同じ拍で、毛が土をなでる
hn=band(1500,6500,55,.6,int(.62*SR)); 
for i in range(8):
    a=C(2)+.55+i*.92
    if a+.6>E_(2): break
    n=int(.57*SR); q=np.arange(n)/n; x=band(1300,6000,500+i,.5,n)*(.65+.35*np.abs(band(18,60,600+i,0.,n)))*np.sin(np.pi*q**.8)**1.2; put(FX,x,a,-34.5,.66-.0*i); put(FX,band(250,900,700+i,1.,n)*np.sin(np.pi*q)**2,a,-41,.6)
    for _ in range(16): crumb(a+r.uniform(.1,.75),r.uniform(-46,-36),r.uniform(.25,.6),.8,1.4)
a=C(4)+1.0      # 土がくずれて、沈む
while a<H0: x=(a-C(4)-1)/3.4; crumb(a,r.uniform(-44,-34)+7*x,r.uniform(.15,.85)); a+=r.exponential(.045-.028*x)
for a_,b_,g in((C(4)+1.,H0,-30),(C(11)+1.,C(11)+4.5,-32)):
    e=ss(a_,a_+(b_-a_)*.8,t)*(1-ss(b_-.05,b_+.25,t))
    for s in(0,1): FX[s]+=band(35,150,90+s+int(a_),.8)*e*10**(g/20)*(1+.3*slow(40+s,.35))
# 柱が伸びる: 太い木のきしみ
n=int(3.6*SR); q=np.arange(n)/SR
for j,(f0,a_,p) in enumerate(((46,1.,.35),(58,1.25,.45),(52,1.5,.75))):
    k=np.cumsum(f0*.55*(1+.5*np.sin(q*2.1+j)+.35*slow(80+j,.3)[:n]))/SR; pl=np.maximum(0,1-(k%1)*9); y=np.convolve(pl-pl.mean(),np.ones(6)/6,'same'); F=np.fft.rfft(y); f=np.fft.rfftfreq(n,1/SR); y=np.fft.irfft(F*sum(np.exp(-((f-c)/w)**2)*g for c,w,g in((190,45,1),(420,70,.7),(860,120,.35))),n); y/=y.std(); put(FX,y*np.sin(np.pi*np.clip(q/3.3,0,1))**.7,C(11)+a_,-39,p)
n=int(1.6*SR); q=np.arange(n)/SR; hit=np.sin(2*np.pi*(40*q+14*(1-np.exp(-q*7))))*np.exp(-q*2.2)*np.minimum(1,q*60); put(FX,hit,C(11)+4.5,-15); put(FX,hit,H1,-17)
for a_ in(2.55,3.55,5.0): put(FX,hit,C(8)+a_,-24)
k=int(1.7*SR); q=np.arange(k)/SR
for s in(0,1):
    def rv(sd,d,lp): h=R(sd+s).normal(0,1,k)*np.exp(-q*d)*np.minimum(1,q*40); h=np.convolve(h,np.ones(lp)/lp,'same'); return h/np.sqrt((h**2).sum())
    O[s]+=D[s]+.30*fftconvolve(D.mean(0),rv(60,3.6,8))[:L]; O[s]+=W_[s]*.8+.7*fftconvolve(W_[s],rv(64,3.4,10))[:L]; O[s]+=FX[s]+.12*fftconvolve(FX[s],rv(68,5.,12))[:L]
cut_=1-on(H0,H1-.02,.10)
O*=cut_
vo=np.zeros(L); d=sys.argv[1] if len(sys.argv)>1 else ''; dk=np.zeros(L)
SEG=[(k_,VO[k_],0.,ln) for k_,_,ln,_2 in LINES if k_!='2-4']+[('2-4',VO['2-4'],0.,S24),('2-4',C(4)+B24,S24,3.79)]
RMS={}
for k_,a_,o_,ln in SEG:
    dk=np.maximum(dk,ss(a_-.15,a_+.15,t)*(1-ss(a_+ln-.05,a_+ln+.5,t))); p=f'{d}/{k_}.wav'
    if d and os.path.exists(p): x=rd(p); x=x*.1/np.sqrt(np.mean(x[np.abs(x)>.01]**2)); x=x[int(o_*SR):int((o_+ln)*SR)]; o=int(a_*SR); vo[o:o+len(x)]+=x[:L-o]
if vo.any(): vo*=10**(-20/20)/np.sqrt(np.mean(vo[np.abs(vo)>.01]**2))
dm=np.zeros(L)
for k_,a_,o_,ln in SEG: dm=np.maximum(dm,ss(a_-.35,a_+.05,t)*(1-ss(a_+ln-.05,a_+ln+.7,t)))
BG=np.load('m/bgm.npy')*10**(-1/20); m0=np.fft.rfft(BG,axis=1); fq=np.fft.rfftfreq(L,1/SR); md=np.fft.irfft(m0*np.exp(-(np.log2(np.maximum(fq,1)/1700)/1.25)**2),L,axis=1)   # 声と重なる高さだけ、さらに引く
B1=BG-md*.40*dm; w_=np.hanning(int(.9*SR)); en=10*np.log10(np.maximum(fftconvolve((B1**2).mean(0),w_/w_.sum(),'same'),1e-9)); BM=B1*10**(np.clip(-32.5-en,-16,-3)*dm/20); M=O*(1-.45*dk)*1.45+BM+vo; k=int(.25*SR); M[:,-k:]*=np.linspace(1,0,k); M[:,:k]*=np.linspace(0,1,k); M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.25*np.tanh((np.abs(M)-.7)/.25)),M)
db=lambda x:round(20*np.log10(x.std()+1e-9),1)
for k_,a0_,o_,ln in SEG: a_,b_=int(a0_*SR),int((a0_+ln)*SR); print(k_,'声',db(vo[a_:b_]),'曲',db(BM[:,a_:b_]),'ほか',db((M-BM-vo)[:,a_:b_]))
print('peak',abs(M).max(),'声',vo.any()); [print(k,round(20*np.log10((O*(1-.35*dk))[:,int(C0[k]*SR):int(C1[k]*SR)].std()+1e-9),1),end=' | ') for k in CUT]
w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1).T*32767).astype('<i2').tobytes()); w.close()
