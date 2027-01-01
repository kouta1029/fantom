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
def gate(ks,f=.3): o=np.zeros(L); [np.maximum(o,ss_(T0[k]-f,T0[k]+.05,t)*(1-ss_(E(k)-.05,E(k)+f,t)),out=o) for k in ks]; return o
air=gate(('5-9','5-10','5-14','5-15','5-17')); cl=gate(('5-16',)); hi_=ss_(T0['5-16']+3,T0['5-16']+20,t); umi=np.maximum(gate(('5-3',)),gate(('5-4',)))
for s in(0,1):
    FX[s]+=band(150,900,10+s,1.1)*(.5+.7*slow(3+s,3.3))*10**(-33/20)*(air+cl*(.5+1.1*hi_))+band(1600,5200,20+s,.7)*(.3+slow(7+s,2.6))*10**(-46/20)*(air+cl*(.6+1.2*hi_))
    FX[s]+=band(90,1500,40+s,1.2)*(.25+.9*slow(43+s,2.1)**2)*10**(-27/20)*umi+band(1500,7000,50+s,.8)*(.1+slow(43+s,2.1)**3)*10**(-38/20)*umi
q_=R(12)
for a in(T0['5-15']+1.2,T0['5-16']+2.5,T0['5-16']+7.2,T0['5-16']+22.6,T0['5-16']+25.9,T0['5-17']+3.6): put(bird(int(a*7)%50,0 if int(a)%2 else 1),a,-38,.3)
def fude(d): n=int(d*SR); q=np.arange(n)/n; return ns(n,500,4200)*np.minimum(1,q*9)*(1-q)**.8*(1+.4*np.sin(q*60))
def wood(f=95,d=.9): n=int(d*SR); q=np.arange(n)/SR; return (sum(np.sin(2*np.pi*f*m*q+m)*np.exp(-q*(9+4*i))*a for i,(m,a) in enumerate(((1,1.),(2.3,.6),(3.9,.4),(6.1,.2))))+ns(n,300,3200)*np.exp(-q*55)*.5)*np.minimum(1,q*900)

def kake(d=.55,n_=14,f0=135,seed=0):      # 大勢のかけ声「えい」(声の帯だけの低い響き。言葉にはしない)
    n=int(d*SR); q=np.arange(n)/SR; x=np.zeros(n); r_=R(seed)
    for _ in range(n_):
        f=f0*r_.uniform(.82,1.35)*(1+.10*np.sin(np.pi*np.clip(q/d,0,1))); o=r_.uniform(0,.05); ph=2*np.pi*np.cumsum(f)/SR; y=sum(np.sin(k_*ph+r_.uniform(0,6))/k_*(np.exp(-((k_*f0-480)/260.)**2)+.55*np.exp(-((k_*f0-1750)/420.)**2)+.08) for k_ in range(1,20)); x+=y*np.clip((q-o)/.05,0,1)*np.clip((d-q)/.28,0,1)**1.3
    return x/np.abs(x).max()*.7
def kishi(d=1.1,f=70,seed=0):      # 綱と木のきしみ
    n=int(d*SR); q=np.arange(n)/SR; r_=R(seed); rate=np.interp(q,np.linspace(0,d,7),r_.uniform(22,60,7)); ph=np.cumsum(rate)/SR; tr_=(np.diff(np.floor(ph),prepend=0)>0)*r_.uniform(.5,1,n); h=np.arange(int(.06*SR))/SR; ir=sum(np.sin(2*np.pi*f*m*h)*np.exp(-h*(60+18*i)) for i,m in enumerate((3.1,5.7,9.2,14.)))
    return fftconvolve(tr_,ir)[:n]*np.sin(np.pi*q/d)**.7*.25
def jihibiki(d):      # 地響き
    n=int(d*SR); q=np.arange(n)/SR; return band(24,85,77,.4,n)*.3*(.6+.4*np.sin(q*7)**2)*np.minimum(1,q*2)*np.minimum(1,(d-q)*2)
put(thump(1.7,40),T0['5-1']+.87,-7); put(wood(80,1.),T0['5-1']+.87,-12); put(tick(1200),T0['5-1']+4.2,-20)
put(whoosh(.6),T0['5-3']-.3,-21); put(whoosh(.5),sh('5-3',1)-.25,-22)
put(wood(70,1.1),T0['5-5']+1.75,-12); put(thump(1.6,38),T0['5-5']+1.75,-9); put(kishi(1.4,60,3),T0['5-5']+1.9,-22)
for i in range(15): put(thump(.35,70+i%3*8),T0['5-5']+5.4+i*.165,-21,.66)
put(kishi(2.4,66,4),T0['5-5']+5.5,-24); put(thump(1.4,44),T0['5-5']+8.0,-14)
for i in range(3): put(wood(88+8*i,.8),T0['5-6']+1.8+.22*i,-13,.4+.08*i)
for i in range(14): put(wood(150+(i*37)%60,.35),T0['5-6']+4.0+.085*i,-22,.3+.03*i)
put(clang(),T0['5-6']+6.05,-15)
put(riser(2.4),T0['5-7']+.6,-25); put(thump(1.4,46),T0['5-7']+3.0,-13); put(thump(1.9,34),T0['5-7']+5.45,-9)
put(tick(900),T0['5-8']+.2,-19); put(fude(.8),T0['5-8']+2.2,-23); put(thump(1.3,48),T0['5-8']+4.6,-13); put(kishi(2.3,58,5),T0['5-8']+5.4,-20)
a0=T0['5-9']; put(jihibiki(6.6),a0+.1,-12)
for i,a in enumerate((.15,1.6,3.0,4.2,5.2)): put(kake(.6,16,132+3*i,i),a0+a,-15+i*.5,.35); put(kake(.6,14,150+3*i,i+9),a0+a+.02,-17+i*.5,.7); put(kishi(1.1,54+3*i,i+20),a0+a+.15,-17,.55); put(thump(.9,46),a0+a+.05,-17)
put(thump(3.2,28),a0+6.0,-4); put(wood(62,1.4),a0+6.0,-9); put(ns(int(1.6*SR),200,2600)*np.exp(-np.arange(int(1.6*SR))/SR*3)*.4,a0+6.02,-19)
for i,a in enumerate((.6,2.4,4.2)): put(kake(.55,12,140,i+30),T0['5-10']+a,-24,.4); put(kishi(1.2,60,i+40),T0['5-10']+a+.1,-22,.6)
for a,g_ in((2.5,-16),(4.8,-14),(6.9,-12)): put(thump(1.2,48),T0['5-11']+a,g_); put(wood(120,.5),T0['5-11']+a,g_-6)
for a in np.arange(3.4,4.7,.1): put(tick(1500),T0['5-11']+a,-31)
for a in np.arange(5.5,6.8,.1): put(tick(1700),T0['5-11']+a,-31)
kz=gate(('5-12',))+gate(('5-13',))*(1-ss_(T0['5-13']+.8,T0['5-13']+1.5,t))
for s in(0,1): FX[s]+=band(180,1400,60+s,1.)*(.4+.9*slow(63+s,1.1))*10**(-26/20)*np.clip(kz,0,1)
put(jihibiki(1.3),T0['5-12']+1.45,-14); put(thump(1.3,46),T0['5-12']+2.9,-13); put(thump(2.2,34),T0['5-13']+2.72,-9); put(kishi(1.4,50,8),T0['5-13']+2.9,-19)
for i,b in enumerate((.1,1.5,2.75)):
    for j in range(5): put(wood(140+30*((i+j)%3),.4),T0['5-14']+b+.1+.22*j,-19-(j%2)*3,.3+.1*j)
    put(thump(1.1,48),T0['5-14']+b+.1,-14)
put(thump(1.5,42),T0['5-15']+2.75,-14)
# 階段を上る足音。木の段を踏む、やわらかく小さな音
def fumi(seed): n=int(.32*SR); q=np.arange(n)/SR; r_=R(seed); f=r_.uniform(78,104); return (np.sin(2*np.pi*f*q)*np.exp(-q*26)+.35*np.sin(2*np.pi*f*2.6*q)*np.exp(-q*38)+ns(n,250,1500)*np.exp(-q*42)*.16)*np.minimum(1,q*160)
b=.9; i=0
while b<19.4: put(fumi(i+100),T0['5-16']+b,-23-(i%2)*1.5+q_.uniform(-1,1),.46+.08*(i%2)); b+=.56+q_.uniform(-.025,.025); i+=1
for s_ in(4.,9.5,14.2): put(kishi(.7,85,int(s_)),T0['5-16']+s_,-31,.5)
put(whoosh(1.6,.7),T0['5-16']+18.6,-25)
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
dn=dn*dn*(3-2*dn); F=np.fft.rfft(BG,axis=1); f=np.fft.rfftfreq(L,1/SR); md=np.fft.irfft(F*np.exp(-(np.log2(np.maximum(f,1)/1700)/1.25)**2),L,axis=1); B1=BG-md*.45*dn; w=np.hanning(int(4*SR)); en=10*np.log10(np.maximum(fftconvolve((B1**2).mean(0),w,'same')/fftconvolve(np.ones(L),w,'same'),1e-9)); up_=np.interp(t-T0['5-16'],(-1,2,10,16,20,23,28,30),(0,-3,-.5,2,3.2,1,-2,0)); g=np.clip(-25+up_-5*dn-en,-12,10); k=int(2*SR); w=np.hanning(k)/np.hanning(k).sum(); g=fftconvolve(np.pad(g,k,mode='edge'),w,'same')[k:-k]; BM=B1*10**(g/20); np.save('m/bm.npy',BM.astype(np.float32)); FXm=FX*(1-.42*dm); M=BM+FXm+vo
M*=10**(1.5/20); M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.2*np.tanh((np.abs(M)-.7)/.2)),M)
for (a,b),l in zip(S,[l for l in edl.L if 'v' in l]): i,j=int(a*SR),int(b*SR); print(l['id'],'声',db(vo[i:j]),'曲',db(BM[:,i:j]),'音',db(FXm[:,i:j]),end=' | ')
print('\npeak',np.abs(M).max()); w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1).T*32767).astype('<i2').tobytes()); w.close()
