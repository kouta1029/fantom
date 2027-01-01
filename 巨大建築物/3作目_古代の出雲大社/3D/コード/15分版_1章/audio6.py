"""声、曲、効果音を合わせる。 -> mix.wav"""
import numpy as np,wave
from scipy.signal import fftconvolve,butter,sosfilt
import edl
SR=48000; TT=edl.END/24; L=int(TT*SR); t=np.arange(L)/SR; r=np.random.default_rng(5); T0={l['id']:l['f0']/24 for l in edl.L}; LL={l['id']:l for l in edl.L}
FX=np.zeros((2,L)); db=lambda x:round(20*np.log10(x.std()+1e-9),1)
def put(x,a,g=0.,p=.5):
    o=int(a*SR); 
    if o<0: x=x[-o:]; o=0
    x=x[:max(0,L-o)]*10**(g/20); FX[0,o:o+len(x)]+=x*np.sqrt(2*(1-p)); FX[1,o:o+len(x)]+=x*np.sqrt(2*p)
def ns(n,lo,hi): x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),r.normal(0,1,n)); return x/x.std()
def whoosh(d=.42,peak=.6):      # 切りかわりの風切り
    n=int(d*SR); q=np.arange(n)/n; e=np.where(q<peak,(q/peak)**2.4,((1-q)/(1-peak))**1.6); return (ns(n,250,1400)*(1-q*.5)+ns(n,1200,6000)*q*.6)*e*.5
def riser(d): n=int(d*SR); q=np.arange(n)/n; return (ns(n,400,5000)*.35+np.sin(2*np.pi*np.cumsum(110*2**(q*1.6))/SR)*.35)*q**2.6
def thump(d=1.1,f=46): n=int(d*SR); q=np.arange(n)/SR; return np.sin(2*np.pi*(f*q+3.2*(1-np.exp(-q*22))))*np.exp(-q*4.2)*np.minimum(1,q*300)+ns(n,300,3000)*np.exp(-q*46)*.16
def clang():      # 鉄を打つ音
    n=int(1.5*SR); q=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*q+i)*np.exp(-q*k)*a for i,(f,k,a) in enumerate(((412,5,.5),(655,6,.42),(1093,7.5,.5),(1740,10,.35),(2630,13,.28),(3890,18,.2),(5210,24,.12))))*np.minimum(1,q*2000)+ns(n,1500,9000)*np.exp(-q*70)*.5+thump(1.5,58)*.8
def tick(f=1900): n=int(.09*SR); q=np.arange(n)/SR; return (np.sin(2*np.pi*f*q)+.4*np.sin(2*np.pi*f*2.7*q))*np.exp(-q*70)
def paper(d):
    n=int(d*SR); e=np.interp(np.arange(n)/SR,np.arange(0,d+.06,.03),r.uniform(0,1,len(np.arange(0,d+.06,.03)))**2.2); return ns(n,1500,9000)*e*np.sin(np.pi*np.arange(n)/n)**.5
def drop():
    n=int(.3*SR); q=np.arange(n)/SR; f=r.uniform(650,1200); return np.sin(2*np.pi*np.cumsum(f*(1+.55*(1-np.exp(-q*22))))/SR)*np.exp(-q*22)*np.minimum(1,q*900)
R=np.random.default_rng
def ss_(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def band(lo,hi,seed,pink=1.,n=L):
    F=np.fft.rfft(R(seed).normal(0,1,n)); f=np.fft.rfftfreq(n,1/SR); x=np.fft.irfft(F/np.sqrt(1+(f/hi)**6)*(f/lo)**2/(1+(f/lo)**2)/np.maximum(f,20)**(pink/2),n); return x/x.std()
def slow(seed,T): k=int(TT/T)+3; v=R(seed).uniform(0,1,k); x=t/T; i=x.astype(int); u=x-i; u=u*u*(3-2*u); return v[i]*(1-u)+v[i+1]*u
import subprocess,glob
def ogg(p):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float); return x/np.sqrt((x**2).mean())
GRV=[ogg(p) for p in sorted(glob.glob('/root/iz1/g/default_gravel_d*.ogg'))]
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
def bird(seed,kind):
    r=R(seed); y=[]
    for j in range(r.integers(2,6)):
        d=r.uniform(.05,.13); n=int(d*SR); q=np.arange(n)/n; f0=r.uniform(3300,5200) if kind else r.uniform(2300,3300); f=f0*(1+(.22*np.sin(np.pi*q) if j%2 else -.25*q))+90*np.sin(q*40); y+=[np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q)**1.3*r.uniform(.5,1),np.zeros(int(r.uniform(.03,.12)*SR))]
    return np.concatenate(y)

def sh(k,i): return T0[k]+LL[k]['sh'][i]['f0']/24
E=lambda k:T0[k]+LL[k]['n']/24
SO=sh('1-12',1); out=1-.93*np.maximum(ss_(T0['1-5']-.2,T0['1-5']+.3,t)*(1-ss_(T0['1-7']+.8,T0['1-7']+2.2,t)),ss_(T0['1-9']-.1,T0['1-9']+.2,t)*(1-ss_(E('1-9')-.1,E('1-9')+.3,t))); out*=1-ss_(SO-.9,SO,t)
for s in(0,1): FX[s]+=band(120,700,10+s,1.1)*(.5+.7*slow(3+s,3.3))*10**(-37/20)*out+band(1600,5200,20+s,.7)*(.3+slow(7+s,2.6)*slow(9,4.7))*10**(-44/20)*out
a=sh('1-1',1)+.1; i=0
while a<E('1-1')-.2: put(step(i)*10**(-36/20),a,0,.5+(.07 if i%2 else -.07)); a+=.58; i+=1
q_=R(12); a=.5; i=0
while a<SO-1:
    if out[int(a*SR)]>.6: put(bird(i,i%3),a,q_.uniform(-42,-33),q_.uniform(.1,.9))
    a+=q_.uniform(.8,2.8); i+=1
def fude(d): n=int(d*SR); q=np.arange(n)/n; return ns(n,500,4200)*np.minimum(1,q*9)*(1-q)**.8*(1+.4*np.sin(q*60))
for i in range(9): put(fude(.8),T0['1-5']+3.0+.42*i,-29,.3+.05*i); put(thump(.5,58),T0['1-5']+3.05+.42*i,-25)
put(fude(1.4),T0['1-6']+.1,-25); put(whoosh(2.2,.6),T0['1-6']+1.8,-21); put(thump(1.4,44),T0['1-6']+4.1,-15); put(thump(1.4,44),T0['1-6']+4.25,-17)
x=t-(T0['1-7']+1.4); y=t-(T0['1-10']+2.0)
for s in(0,1): FX[s]+=band(300,2600,80+s,.9)*(np.exp(-(x/.9)**2)*10**(-32/20)+np.exp(-((y-1.6)/1.1)**2)*10**(-29/20)+np.exp(-((t-T0['1-9']-3.9)/.9)**2)*10**(-31/20))
put(riser(1.9),T0['1-8']+.5,-24); put(thump(1.6,42),T0['1-8']+3.0,-12); put(thump(2.,38),T0['1-9']+2.9,-11); put(fude(1.6),T0['1-9']+1.4,-28)
put(whoosh(1.4,.8),SO-1.2,-17); n=int(1.6*SR); q=np.arange(n)/SR; put(np.sin(2*np.pi*(40*q+14*(1-np.exp(-q*7))))*np.exp(-q*2.2)*np.minimum(1,q*60),SO-.12,-13)
so=ss_(SO-.4,SO+.1,t)
for s in(0,1): FX[s]+=band(28,140,90+s,.8)*so*10**(-29/20)+band(90,420,94+s,1.)*so*10**(-37/20)
for a_ in(sh('1-7',1)+.3,sh('1-7',1)+1.1): put(drop(),a_,-24,.3)
k=int(1.3*SR); q=np.arange(k)/SR
for s in(0,1): h=r.normal(0,1,k)*np.exp(-q*4.5); h=np.convolve(h,np.ones(6)/6,'same'); h/=np.sqrt((h**2).sum()); FX[s]+=.20*fftconvolve(FX[s],h)[:L]
e_=int((TT-.30)*SR); FX[:,e_:]*=np.exp(-np.arange(L-e_)/SR*10); FX[:,:SR]*=np.linspace(0,1,SR)**.7
vo=np.zeros(L); dm=np.zeros(L); S=[]
for a,x in edl.VOX: x=x*.1/np.sqrt(np.mean(x[np.abs(x)>.01]**2)); o=int(a*SR); vo[o:o+len(x)]+=x[:L-o]; ss=lambda p,q:np.clip((t-p)/(q-p),0,1); b=a+len(x)/SR; dm=np.maximum(dm,ss(a-.12,a+.03)*(1-ss(b-.03,b+.25))); S.append((a,b))
BG=np.load('m/bgm.npy')
# 声の下では曲を下げるが、短い息つぎでは戻さない。上げ下げは1秒ほどかけ、下げ幅は一定にする
sp=[]
for a,b in S:
    if sp and a-sp[-1][1]<1.6: sp[-1][1]=b
    else: sp.append([a,b])
dn=np.zeros(L)
for a,b in sp: dn=np.maximum(dn,np.clip((t-a+.7)/.7,0,1)*np.clip((b+1.-t)/1.,0,1))
dn=dn*dn*(3-2*dn); F=np.fft.rfft(BG,axis=1); f=np.fft.rfftfreq(L,1/SR); md=np.fft.irfft(F*np.exp(-(np.log2(np.maximum(f,1)/1700)/1.25)**2),L,axis=1); B1=BG-md*.45*dn; w=np.hanning(int(4*SR)); en=10*np.log10(np.maximum(fftconvolve((B1**2).mean(0),w,'same')/fftconvolve(np.ones(L),w,'same'),1e-9)); g=np.clip(-25-5*dn-en,-12,10); k=int(2*SR); w=np.hanning(k)/np.hanning(k).sum(); g=fftconvolve(np.pad(g,k,mode='edge'),w,'same')[k:-k]; BM=B1*10**(g/20); np.save('m/bm.npy',BM.astype(np.float32)); FXm=FX*(1-.42*dm); M=BM+FXm+vo
M*=10**(1.5/20); M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.2*np.tanh((np.abs(M)-.7)/.2)),M)
for (a,b),l in zip(S,[l for l in edl.L if 'v' in l]): i,j=int(a*SR),int(b*SR); print(l['id'],'声',db(vo[i:j]),'曲',db(BM[:,i:j]),'音',db(FXm[:,i:j]),end=' | ')
print('\npeak',np.abs(M).max()); w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1).T*32767).astype('<i2').tobytes()); w.close()
