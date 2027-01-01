"""1章の音。すべて計算で作る。声の置き場所は plan.py から。 audio1.py [声のフォルダ]"""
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
f3,f4,f5,f8=C0['1-3'],C0['1-4'],C0['1-5'],C0['1-8']; sf=f8+SOIL
air=(1-.96*ss(f4-.05,f4+.25,t)*(1-ss(f5-.05,f5+.3,t)))*(1-ss(sf-.9,sf+.05,t))      # 図解のあいだと地面の下では、外の音が消える
for s in(0,1):
    O[s]+=band(120,700,10+s,1.1)*(.5+.7*slow(3+s,3.3))*10**(-37/20)*air; O[s]+=band(1600,5200,20+s,.7)*(.3+1.*slow(7+s,2.6)*slow(9,4.7))*10**(-44/20)*air
# 砂利を踏む足音(1-1、1-2の初め、1-6)。カメラの上下と同じ拍
# 砂利の録音(freesound 179341、lolamadeus、CC0)を細かく切り、かかと→つま先の順に崩れる一歩にまとめる
import subprocess,glob
def ogg(p):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float); return x/np.sqrt((x**2).mean())
GRV=[ogg(p) for p in sorted(glob.glob('g/default_gravel_d*.ogg'))]
def rs(x,r): return np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x)
def step(seed):
    r=R(seed); n=int(.75*SR); x=np.zeros(n)
    def add(y,o,g): o=int(o*SR); y=y[:n-o]; x[o:o+len(y)]+=y*g
    d=seed%2
    add(rs(GRV[d],r.uniform(.80,.92)),.0,.75)                       # かかとが沈む
    add(rs(GRV[2+seed%3],r.uniform(.78,.92)),.025,.85); add(rs(GRV[2+(seed+1)%3],r.uniform(.80,.98)),.17+r.uniform(-.015,.02),.70)   # 体重がかかって崩れ、つま先で蹴る
    for _ in range(46):                                             # はじかれた小石
        g=GRV[r.integers(0,5)]; m=int(r.uniform(.010,.032)*SR); a=r.integers(0,int(.2*SR)); y=rs(g[a:a+m*2],r.uniform(.8,1.35))[:m]; o=min(.62,.05+r.gamma(2.,.085)); add(y*np.hanning(len(y))**.6,o,r.uniform(.15,.75)*np.exp(-o*3.2))
    F=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); F*=(f/110)**2/(1+(f/110)**2)/np.sqrt(1+(f/5200)**4)*(1+.9*np.exp(-(np.log2(np.maximum(f,1)/650)/.9)**2)); x=np.fft.irfft(F,n)
    q=np.arange(n)/SR; x*=np.clip(q/.004,0,1)*np.clip((.74-q)/.15,0,1); return x/np.sqrt((x[:int(.35*SR)]**2).mean())
STEPS=np.zeros((2,L)); k='1-1'
for i in range(1,60):                                               # 歩きは砂利の境内だけ。石畳に立つ1-6には入れない
    u=i/1.72
    if SPL/24+.02<u<C1[k]-C0[k]-.25:
        vo_=any(VO[q]-.1<C0[k]+u<VO[q]+ln for q,_,ln,_2 in LINES); x=step(i)*10**((-38.5 if vo_ else -36)/20)*10**(r_/20 if (r_:=R(i).normal(0,.8)) else 0); o=int((C0[k]+u-.02)*SR); x=x[:L-o]; pn=.5+(.07 if i%2 else -.07); STEPS[0,o:o+len(x)]+=x*np.sqrt(2*(1-pn)); STEPS[1,o:o+len(x)]+=x*np.sqrt(2*pn); print('足音',round(C0[k]+u,2),'声と重なる' if vo_ else '')
# 鳥: 短い下がり声と、遠くのさえずり
def bird(seed,kind):
    r=R(seed); y=[]
    for j in range(r.integers(2,6)):
        d=r.uniform(.05,.13); n=int(d*SR); q=np.arange(n)/n; f0=r.uniform(3300,5200) if kind else r.uniform(2300,3300); f=f0*(1+(.22*np.sin(np.pi*q) if j%2 else -.25*q))+90*np.sin(q*40); y+=[np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q)**1.3*r.uniform(.5,1),np.zeros(int(r.uniform(.03,.12)*SR))]
    return np.concatenate(y)
r=R(12); a=.8; i=0
while a<sf-1.2:
    if not f4-.3<a<f5+.5: put(D,bird(i,i%3),a,r.uniform(-43,-33),r.uniform(.1,.9))
    a+=r.uniform(.7,2.6); i+=1
k=int(1.9*SR); q=np.arange(k)/SR
for s in(0,1): h=R(60+s).normal(0,1,k)*np.exp(-q*3.6)*np.minimum(1,q*40); h=np.convolve(h,np.ones(8)/8,'same'); h/=np.sqrt((h**2).sum()); O[s]+=D[s]+.30*fftconvolve(D.mean(0),h)[:L]
# 和音と低い弦
r=R(8)
def chord(c0,c1,a,b,ms,g,br=1.):
    e=ss(c0,c0+a,t)*(1-ss(c1-b,c1,t)); B=np.zeros((2,L))
    for j,m in enumerate(ms):
        f=440*2**((m-69)/12)
        for s in(0,1):
            for d in(-.16,.12):
                ph=r.uniform(0,6.28)
                for h,hg in((1,1),(2,.30*br),(3,.12*br),(4,.05*br)): B[s]+=(1,.8,.5,.34,.18)[j]*hg*np.sin(2*np.pi*(f*h+d*(1+.4*s))*t+ph*h)
    B/=B[:,int((c0+a)*SR):int((c1-b)*SR)].std(); O[:]+=B*e*10**(g/20)
# (和音と低い弦は bgm1.py の曲に置きかえた)
x=t-(f5+1.2); O+=np.stack([band(300,2600,80+s,.9)*np.exp(-((x-2.0)/1.15)**2)*10**(-27/20)*(1+(.5 if s else -.5)*np.clip((x-2)/2,-1,1)) for s in(0,1)])   # 線が風に消える
n=int(1.4*SR); q=np.arange(n)/SR
for a_,g in((C0['1-7']+1.0,-22),): put(O,np.sin(2*np.pi*(55*q))*np.exp(-q*3)*np.minimum(1,q*30),a_,g)
# 地面の下: 通り抜ける低い音、こもった響き、しずく
g_=ss(sf-.5,sf+.15,t); fin=1-.0*t
for s in(0,1): O[s]+=band(28,140,90+s,.8)*g_*10**(-28/20)*(1+.25*np.sin(2*np.pi*t/3.1+s)); O[s]+=band(90,420,94+s,1.)*g_*10**(-37/20)
n=int(1.6*SR); q=np.arange(n)/SR; put(O,np.sin(2*np.pi*(40*q+14*(1-np.exp(-q*7))))*np.exp(-q*2.2)*np.minimum(1,q*60),sf-.12,-13)
for a_ in(sf+.55,sf+1.0,sf+1.35,sf+1.9,sf+2.2): m=int(.25*SR); z=np.arange(m)/SR; put(O,np.convolve(R(int(a_*100)).normal(0,1,m),np.ones(20)/20,'same')*np.exp(-z*26),a_,-24,R(int(a_*9)).uniform(.2,.8))
vo=np.zeros(L); d=sys.argv[1] if len(sys.argv)>1 else ''; dk=np.zeros(L)
for k_,p_,ln,q_ in LINES:
    a_=VO[k_]; dk=np.maximum(dk,ss(a_-.15,a_+.15,t)*(1-ss(a_+ln-.05,a_+ln+.5,t))); p=f'{d}/{k_}.wav'
    if d and os.path.exists(p): x=rd(p); x=x*.1/np.sqrt(np.mean(x[np.abs(x)>.01]**2)); o=int(a_*SR); vo[o:o+len(x)]+=x[:L-o]
if vo.any(): vo*=10**(-20/20)/np.sqrt(np.mean(vo[np.abs(vo)>.01]**2))
dm=np.zeros(L)
for k_,p_,ln,q_ in LINES: dm=np.maximum(dm,ss(VO[k_]-.35,VO[k_]+.05,t)*(1-ss(VO[k_]+ln-.05,VO[k_]+ln+.7,t)))
BG=np.load('m/bgm.npy')*10**(-1/20); m0=np.fft.rfft(BG,axis=1); fq=np.fft.rfftfreq(L,1/SR); md=np.fft.irfft(m0*np.exp(-(np.log2(np.maximum(fq,1)/1700)/1.25)**2),L,axis=1)   # 声と重なる高さだけ、さらに引く
B1=BG-md*.40*dm; w_=np.hanning(int(.9*SR)); en=10*np.log10(np.maximum(fftconvolve((B1**2).mean(0),w_/w_.sum(),'same'),1e-9)); BM=B1*10**(np.clip(-32.5-en,-16,-3)*dm/20); M=O*(1-.45*dk)*1.45+STEPS+BM+vo; k=int(.25*SR); M[:,-k:]*=np.linspace(1,0,k); M[:,:k]*=np.linspace(0,1,k); M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.25*np.tanh((np.abs(M)-.7)/.25)),M)
db=lambda x:round(20*np.log10(x.std()+1e-9),1)
for k_,p_,ln,q_ in LINES: a_,b_=int(VO[k_]*SR),int((VO[k_]+ln)*SR); print(k_,'声',db(vo[a_:b_]),'曲',db(BM[:,a_:b_]),'ほか',db((M-BM-vo)[:,a_:b_]))
print('peak',abs(M).max(),'声',vo.any()); [print(k,round(20*np.log10((O*(1-.35*dk))[:,int(C0[k]*SR):int(C1[k]*SR)].std()+1e-9),1),end=' | ') for k in CUT]
w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1).T*32767).astype('<i2').tobytes()); w.close()
