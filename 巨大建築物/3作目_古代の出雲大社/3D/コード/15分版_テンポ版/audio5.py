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
for l in edl.L:
    a=l['f0']/24
    for i,s in enumerate(l['sh']):
        if l['id'] in() or (l['f0']==0 and i==0): continue
        put(whoosh(),a+s['f0']/24-.25,-25 if i else -27,.35 if i%2 else .65)
    for x in l['tl']:
        if x['h']: put(thump(1.2 if x['h']==2 else .6,44 if x['h']==2 else 62),a+(x['f0']+1)/24,-9 if x['h']==2 else -17)
def sh(k,i): return T0[k]+LL[k]['sh'][i]['f0']/24
def rumble(d):      # 遠くで崩れる音
    n=int(d*SR); q=np.arange(n)/SR; x=ns(n,28,150)*np.minimum(1,q/.05)*np.exp(-q*1.1)
    for _ in range(26): a=int(r.uniform(0,d*.6)*SR); m=int(.22*SR); m=min(m,n-a); w_=np.arange(m)/SR; x[a:a+m]+=ns(m,120,1500)*np.exp(-w_*r.uniform(16,40))*r.uniform(.2,.9)*np.exp(-a/SR*.9)
    return x*.5
def creak(d):
    n=int(d*SR); q=np.arange(n)/SR; f=70+18*np.sin(q*3.1)+9*np.sin(q*8.3); p=np.cumsum(f)/SR; g=(p%1<.12).astype(float); return sosfilt(butter(2,[260,1500],'band',fs=SR,output='sos'),g-g.mean())*np.sin(np.pi*q/d)*3
put(riser(1.5),sh('T-12',1)-1.5,-26); put(rumble(3.6),sh('T-12',1),-10); put(riser(1.9),sh('T-16',1)-1.9,-17); put(thump(2.,38),sh('T-16',1)+.02,-7)
put(paper(.5),T0['T-7'],-22)
for a_ in(.02,.26): put(ns(int(.24*SR),500,5000)*np.hanning(int(.24*SR)),T0['T-8']+a_,-19)
for a_ in(1.10,1.27,1.44): put(ns(int(.18*SR),500,5000)*np.hanning(int(.18*SR)),T0['T-14']+a_,-17); put(thump(.8,52),T0['T-14']+a_+.08,-11)
for a_ in(0,.4,.8,1.2,1.6): put(thump(.8,50),T0['T-15']+a_,-11)
for j in range(18): put(tick(900+45*j),T0['T-9']+2.4*(j/18)**.6,-27)
put(creak(2.6),T0['T-10']+.1,-24,.4); x_=ns(int(3.*SR),180,900)*(.6+.4*np.sin(np.arange(int(3.*SR))/SR*2.4))*np.hanning(int(3.*SR)); put(x_,T0['T-11']-.2,-22,.4); put(ns(int(3.*SR),900,5000)*np.hanning(int(3.*SR)),T0['T-11']-.2,-36,.7)
for j in range(5): n=int(.5*SR); q=np.arange(n)/n; j<3 and put(ns(n,1300,6000)*np.sin(np.pi*q**.8)**1.3,sh('T-6',1)+.1+j*.6,-31,.6)
for i_ in range(7): put(tick(1300+110*i_),T0['T-17']+.12+.13*i_,-20,.25+.08*i_)
k=int(1.3*SR); q=np.arange(k)/SR
for s in(0,1): h=r.normal(0,1,k)*np.exp(-q*4.5); h=np.convolve(h,np.ones(6)/6,'same'); h/=np.sqrt((h**2).sum()); FX[s]+=.20*fftconvolve(FX[s],h)[:L]
e_=int((TT-.30)*SR); FX[:,e_:]*=np.exp(-np.arange(L-e_)/SR*10)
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
dn=dn*dn*(3-2*dn); F=np.fft.rfft(BG,axis=1); f=np.fft.rfftfreq(L,1/SR); md=np.fft.irfft(F*np.exp(-(np.log2(np.maximum(f,1)/1700)/1.25)**2),L,axis=1); B1=BG-md*.45*dn; w=np.hanning(int(4*SR)); en=10*np.log10(np.maximum(fftconvolve((B1**2).mean(0),w,'same')/fftconvolve(np.ones(L),w,'same'),1e-9)); g=np.clip(-23.5-6*dn-en,-12,10); k=int(2*SR); w=np.hanning(k)/np.hanning(k).sum(); g=fftconvolve(np.pad(g,k,mode='edge'),w,'same')[k:-k]; BM=B1*10**(g/20); np.save('m/bm.npy',BM.astype(np.float32)); FXm=FX*(1-.42*dm); M=BM+FXm+vo
M*=10**(1.5/20); M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.2*np.tanh((np.abs(M)-.7)/.2)),M)
for (a,b),l in zip(S,[l for l in edl.L if 'v' in l]): i,j=int(a*SR),int(b*SR); print(l['id'],'声',db(vo[i:j]),'曲',db(BM[:,i:j]),'音',db(FXm[:,i:j]),end=' | ')
print('\npeak',np.abs(M).max()); w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1).T*32767).astype('<i2').tobytes()); w.close()
