"""声、曲、効果音を合わせる -> mix.wav 。声の下げ方と音量のそろえ方は3作目のテンポ版と同じ"""
import numpy as np,wave,glob,subprocess
from scipy.signal import fftconvolve,butter,sosfilt
import edl,os;FULL=os.environ.get("FULL")   # 本編とつなぐときはFULL=1（終わりを消さない）
SR=48000;TT=edl.END/24;L=int(TT*SR);t=np.arange(L)/SR;r=np.random.default_rng(5);T0={s['id']:s['f0']/24 for s in edl.S};SH={k:f/24 for s in edl.S for k,f,n in s['sh']};LN={k:n/24 for s in edl.S for k,f,n in s['sh']}
FX=np.zeros((2,L));db=lambda x:round(20*np.log10(x.std()+1e-9),1)
def put(x,a,g=0.,p=.5):
    o=int(a*SR)
    if o<0: x=x[-o:];o=0
    x=x[:max(0,L-o)]*10**(g/20);FX[0,o:o+len(x)]+=x*np.sqrt(2*(1-p));FX[1,o:o+len(x)]+=x*np.sqrt(2*p)
def ns(n,lo,hi): x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),r.normal(0,1,n));return x/x.std()
def whoosh(d=.42,peak=.6): n=int(d*SR);q=np.arange(n)/n;e=np.where(q<peak,(q/peak)**2.4,((1-q)/(1-peak))**1.6);return (ns(n,250,1400)*(1-q*.5)+ns(n,1200,6000)*q*.6)*e*.5
def riser(d): n=int(d*SR);q=np.arange(n)/n;return (ns(n,400,5000)*.35+np.sin(2*np.pi*np.cumsum(110*2**(q*1.6))/SR)*.35)*q**2.6
def thump(d=1.1,f=46): n=int(d*SR);q=np.arange(n)/SR;return np.sin(2*np.pi*(f*q+3.2*(1-np.exp(-q*22))))*np.exp(-q*4.2)*np.minimum(1,q*300)+ns(n,300,3000)*np.exp(-q*46)*.16
def fire(d,k=1.):
    """炎のうなりと、木のはぜる音"""
    n=int(d*SR);q=np.arange(n)/SR;e=np.interp(q,np.arange(0,d+.2,.09),.6+.4*r.random(len(np.arange(0,d+.2,.09))));x=(ns(n,40,260)*.55+ns(n,260,1800)*.16)*e
    for _ in range(int(d*17*k)): a=int(r.uniform(0,d)*SR);m=min(n-a,int(r.uniform(.004,.03)*SR));x[a:a+m]+=ns(max(m,40),900,9000)[:m]*np.exp(-np.arange(m)/m*5)*r.uniform(.2,1.5)**2
    f=np.minimum(1,np.minimum(q/.12,(d-q)/.25));return x*f*.3
def wind(d,lo=180,hi=900): n=int(d*SR);q=np.arange(n)/SR;return ns(n,lo,hi)*(.6+.4*np.sin(q*2.4))*np.hanning(n)
def coin(): 
    n=int(.7*SR);q=np.arange(n)/SR;b=r.uniform(.92,1.1);return sum(np.sin(2*np.pi*f*b*q+i)*np.exp(-q*k)*a for i,(f,k,a) in enumerate(((3120,16,.5),(4710,20,.45),(6890,26,.35),(9400,34,.2))))*np.minimum(1,q*4000)+ns(n,2500,11000)*np.exp(-q*160)*.3
def bell(d=2.5): n=int(d*SR);q=np.arange(n)/SR;return sum(np.sin(2*np.pi*f*q)*np.exp(-q*k)*a for f,k,a in((1480,2.2,.4),(2965,3.2,.3),(4120,4.5,.2),(5930,7,.12)))*np.minimum(1,q*900)
def step(i,lo=60,hi=700): n=int(.2*SR);q=np.arange(n)/SR;return thump(.2,70)*.5+ns(n,lo,hi)*np.exp(-q*30)*.4
G=[]
for f in sorted(glob.glob('g/*.ogg')): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float);G.append(x/np.abs(x).max())
for j,(k,a) in enumerate(SH.items()):
    if j: put(whoosh(),a-.25,-26,.35 if j%2 else .65)
for s in edl.S:
    for x in s['tx']: put(thump(1.2 if x[6]==2 else .6,44 if x[6]==2 else 62),(s['f0']+x[1])/24,-9 if x[6]==2 else -17)
put(wind(3.,120,700),0,-30);put(bell(),SH['1b']+.05,-24,.62)
for i in range(3): put(step(i),SH['3a']+.10+i*.42,-13)
put(riser(2.),SH['4b']-2.,-19);put(fire(LN['4b']+.5,1.4),SH['4b'],-6);put(fire(LN['5a']+LN['5b'],.8),SH['5a'],-14);put(fire(LN['6a'],.5),SH['6a'],-20);put(wind(2.4),SH['6a'],-27)
put(wind(5.,300,1600),SH['7a'],-29)
for i in range(4): put(G[i%len(G)]*.8,SH['7a']+.12+i*.47,-13,.45+.1*(i%2))
for i in range(26): put(G[r.integers(len(G))],SH['7b']+r.uniform(0,2.7),r.uniform(-28,-20),r.uniform(.2,.8))
for i in range(12): put(coin(),SH['8a']+.03+i*.115,r.uniform(-25,-19),r.uniform(.35,.65))
for i in range(5): put(coin(),SH['8b']+.25+i*.32,-23)
n=int(3.3*SR);put(ns(n,90,700)*(.55+.45*np.sin(np.arange(n)/SR*2.2))*np.hanning(n),SH['9a']-.1,-20,.4);put(ns(n,900,5000)*np.hanning(n)*(.6+.4*np.sin(np.arange(n)/SR*2.2+1)),SH['9a']-.1,-33,.7)
for i in range(5): m=int(.28*SR);put(ns(m,200,1400)*np.hanning(m),SH['9b']+.25+i*.30,-25,.3+.1*i)
put(thump(.7,70),SH['9b']+1.95,-13);put(fire(LN['10a']+.3,1.2),SH['10a'],-12);put(fire(LN['10b']+.3,.6),SH['10b'],-19)
m=int(.6*SR);put(ns(m,1500,9000)*np.hanning(m)*r.uniform(.6,1,m),SH['11a'],-28)
for i in range(4): put(ns(int(.5*SR),150,1100)*np.exp(-np.arange(int(.5*SR))/SR*7),SH['11b']+i*.25,-20,.35+.1*i)
put(whoosh(.7,.4),SH['12a']+.05,-15);put(fire(LN['12a']+.2,1.4),SH['12a'],-9);put(fire(LN['12b']+.2,.7),SH['12b'],-15)
f=fire(LN['13a']+.1,2.);put(f*np.linspace(.6,1.6,len(f)),SH['13a'],-3);x=fire(1.3,1.4)[::-1]*np.linspace(1.5,.4,int(1.3*SR))**2;put(x,SH['13b'],-4);put(riser(1.35)*1.,SH['13b']-.1,-15);put(thump(2.2,36),SH['13b']+30/24,-5)
k=int(1.3*SR);q=np.arange(k)/SR
for s in(0,1): h=r.normal(0,1,k)*np.exp(-q*4.5);h=np.convolve(h,np.ones(6)/6,'same');h/=np.sqrt((h**2).sum());FX[s]+=.20*fftconvolve(FX[s],h)[:L]
vo=np.zeros(L);dm=np.zeros(L);S=[]
for s in edl.S:
    w=wave.open(f"v/{s['id']}.wav");x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.;assert w.getframerate()==SR;x=x*.1/np.sqrt(np.mean(x[np.abs(x)>.01]**2));a=s['f0']/24+.06;o=int(a*SR);vo[o:o+len(x)]+=x[:L-o];ss=lambda p,q:np.clip((t-p)/(q-p),0,1);b=a+len(x)/SR;dm=np.maximum(dm,ss(a-.12,a+.03)*(1-ss(b-.03,b+.25)));S.append((a,b))
BG=np.load('m/bgm.npy');sp=[]
for a,b in S:
    if sp and a-sp[-1][1]<1.6: sp[-1][1]=b
    else: sp.append([a,b])
dn=np.zeros(L)
for a,b in sp: dn=np.maximum(dn,np.clip((t-a+.7)/.7,0,1)*np.clip((b+1.-t)/1.,0,1))
dn=dn*dn*(3-2*dn);Fq=np.fft.rfft(BG,axis=1);f=np.fft.rfftfreq(L,1/SR);md=np.fft.irfft(Fq*np.exp(-(np.log2(np.maximum(f,1)/1700)/1.25)**2),L,axis=1);B1=BG-md*.45*dn;w=np.hanning(int(4*SR));en=10*np.log10(np.maximum(fftconvolve((B1**2).mean(0),w,'same')/fftconvolve(np.ones(L),w,'same'),1e-9));g=np.clip(-23.5-6*dn-en,-12,10);k=int(2*SR);w=np.hanning(k)/np.hanning(k).sum();g=fftconvolve(np.pad(g,k,mode='edge'),w,'same')[k:-k];BM=B1*10**(g/20);FXm=FX*(1-.42*dm);M=BM+FXm+vo
e=int((TT-(0. if FULL else .35))*SR);M[:,e:]*=np.linspace(1,0,L-e)**1.5;M*=10**(1.3/20);M=np.where(np.abs(M)>.56,np.sign(M)*(.56+.185*np.tanh((np.abs(M)-.56)/.185)),M)
for (a,b),l in zip(S,edl.S): i,j=int(a*SR),int(b*SR);print(l['id'],'声',db(vo[i:j]),'曲',db(BM[:,i:j]),'音',db(FXm[:,i:j]))
print('最大',np.abs(M).max());w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((M.T*.92*32767).astype('<i2').tobytes());w.close()
