import numpy as np,json,wave,re,math,sys,time
from numba import njit,prange
import numba; numba.set_num_threads(2)
"""2作目の音。声、場所の音、低い和音、場面の音を、すべて計算で作る(素材は使わない)。冒頭40秒は承認済みの音をそのまま使う
使い方: snd.py → narr.wav(声だけ) と mix.wav(全部)"""
SR=48000;B='/home/claude/';VO='/mnt/project-files/2作目_オーシャンスパイラル/音声/'
TL=json.load(open(B+'fig/timeline.json'));T0=40.;TT=TL['total'];L=int(round((TT-T0)*SR));CU={c['id']:c for c in TL['cuts']};SH=TL['shots']
rng=np.random.default_rng
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.;sr=w.getframerate();k=np.nonzero(np.abs(a)>.004)[0];lead=k[0]/sr;m=int(len(a)*SR/sr);F=np.fft.rfft(a);G=np.zeros(m//2+1,complex);q=min(len(F),len(G));G[:q]=F[:q];return np.fft.irfft(G,m)*m/len(a),lead
def save(p,x): w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1).T*32767).astype('<i2').tobytes());w.close()
db=lambda d:10**(d/20)
def smooth(x,n): k=np.hanning(n+2)[1:-1];k/=k.sum();return np.convolve(np.pad(x,(n//2,n-1-n//2),'edge'),k,'valid')
# ---- 声 ----
vo=np.zeros(L)
for c in TL['cuts']:
    x,lead=rd(VO+c['id']+'.wav');n=len(c['seg'])
    for j,(a,b,o) in enumerate(c['seg']):
        i0=max(0,int((lead+a-(.03 if j==0 else .0))*SR));i1=min(len(x),int((lead+b+(.12 if j==n-1 else 0))*SR));y=x[i0:i1].copy();f=int(.008*SR);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);p=int((c['t']-T0+o-(.03 if j==0 else 0))*SR);vo[p:p+len(y)]+=y[:L-p]
vo*=db(-20)/np.sqrt(np.mean(vo[np.abs(vo)>.01]**2))
e=np.abs(vo[:L//480*480]).reshape(-1,480).max(1);e=np.maximum.accumulate(np.lib.stride_tricks.sliding_window_view(np.pad(e,(12,40)),53),1)[:,-1][:len(e)];duck=smooth((e>.02).astype(float),45)   # 声のあるところ(100Hz)
def up(g): return np.interp(np.arange(L)/480,np.arange(len(g)),g).astype(np.float32)
if __name__=='__main__' and 'narr' in sys.argv: save(B+'snd/narr.wav',np.stack([vo,vo])); sys.exit()
# ---- 場所の音の輪(64秒で一周。FFTで作るのでつなぎ目が出ない) ----
P=64;N=P*SR;tt=np.arange(N)/SR;f_=np.fft.rfftfreq(N,1/SR)
def band(lo,hi,seed,pink=1.,n=6): x=np.fft.irfft(np.fft.rfft(rng(seed).normal(0,1,N))*1/np.sqrt(1+(f_/hi)**n)*(f_/lo)**2/(1+(f_/lo)**2)/np.maximum(f_,20)**(pink/2),N);return x/x.std()
lf=lambda k,p=0.:np.sin(2*np.pi*tt*k/P+p)
def tone(fs,amp,seed,wob=.0): 
    r=rng(seed);o=np.zeros(N)
    for f,a in zip(fs,amp): f=round(f*P)/P;o+=a*np.sin(2*np.pi*f*tt+r.uniform(0,6.28)+wob*lf(3+int(f)%5,r.uniform(0,6)))
    return o/o.std()
def st(fn): return np.stack([fn(0),fn(1)]).astype(np.float32)
def B_(k):
    if k=='sea': return st(lambda s:band(180,5200,10+s)*(.55+.45*lf(16,.8*s)*lf(9,1))+.55*band(1500,9500,20+s,.4)*np.clip(.55+.45*lf(16,.8-.8*s)*lf(9,1),0,1)**2)
    if k=='storm': return st(lambda s:band(70,2400,110+s,1.2)*(.7+.3*lf(13,s)*lf(5,1))+.6*band(400,7000,120+s,.6)*(.6+.4*lf(11,1+s)))
    if k=='wind': return st(lambda s:band(220,900,130+s,.8)*(.5+.5*np.clip(.5+.5*lf(7,s)*lf(3,2),0,1)))
    if k=='rain': return st(lambda s:band(1800,11000,140+s,.2))
    if k=='muf': return st(lambda s:band(60,420,40+s)*(.8+.2*lf(6,s)))
    if k=='deep': return st(lambda s:band(26,95,50+s,.6)*(1+.28*lf(12,s)))
    if k=='air': return st(lambda s:band(90,1100,60+s,1.4))
    if k=='hum': return st(lambda s:tone((50,100,150,200,300),(1,.55,.25,.15,.06),70+s,.4)+.35*band(80,700,72+s,1.2))
    if k=='mach': return st(lambda s:tone((49.5,99,148.5,198,297,396,594),(1,.8,.6,.45,.3,.18,.08),80+s,1.2)*(1+.12*lf(96,s))+.8*band(120,1600,82+s,1.))
    if k=='gon': return st(lambda s:tone((61,122,183,244),(1,.4,.18,.08),90+s,.6)+.7*band(140,1300,92+s,1.3)*(1+.1*lf(8,s)))
    if k=='pour': return st(lambda s:band(420,7500,150+s,.7)*(1+.10*lf(200,s)))
    if k=='boat': return st(lambda s:(tone((29,58,87,116,174),(1,.9,.6,.4,.2),180+s,.5)+.7*band(70,520,182+s,1.))*(.72+.28*np.clip(lf(round(9.7*P),s*.3),-1,1)))
    if k=='tun': return st(lambda s:band(60,900,160+s,1.3)+.6*tone((44,88,132),(1,.5,.3),162+s,.8))
    if k=='press': return st(lambda s:tone((120,240,360,480,720),(1,.7,.5,.25,.12),170+s,.3)+.3*band(300,2500,172+s))
# ショットごとの場所の音 (名前, dB)
U=(('muf',-39),('deep',-33)); FIG=(('deep',-37),('air',-46))
PL={'1-1':(('sea',-29),('wind',-40),('boat',-39)),'1-2':(('sea',-29),('wind',-40)),'1-4a':(('muf',-30),('deep',-30)),'1-5a':(('air',-36),('hum',-44)),'1-5b':(('air',-38),('hum',-46)),'1-6a':U,'1-9':U,'2-1':(('air',-36),('deep',-34)),'2-2':(('air',-40),('muf',-38)),'2-5':(('muf',-33),('deep',-31)),'2-6a':U,'2-8a':(('storm',-29),('rain',-38),('wind',-33)),'2-8b':(('muf',-31),('deep',-29)),'2-10':(('sea',-30),('mach',-44)),'2-11':(('air',-40),),'3-1':(('air',-36),('muf',-42)),'3-5a':(('air',-37),('muf',-41)),'3-6':(('gon',-31),('air',-40)),'3-9':U,'3-11':(('deep',-29),('muf',-38)),'3-12':(('air',-35),('hum',-40),('deep',-36)),'4-1':(('gon',-31),('deep',-36)),'4-2b':(('gon',-32),('deep',-36)),'4-3a':(('tun',-34),),'4-4b':(('gon',-33),('deep',-34)),'4-5a':(('mach',-29),),'4-6':(('mach',-30),('hum',-38)),'4-7':(('air',-42),),'4-8':U,'4-10':U,'5-1a':(('gon',-32),('deep',-34)),'5-2a':(('muf',-32),('sea',-46)),'5-2b':(('air',-40),),'5-3':(('deep',-29),('gon',-40)),'5-4':(('gon',-34),('deep',-34)),'5-7':(('gon',-35),('deep',-34)),'5-9':(('deep',-29),),'6-1':(('deep',-29),),'6-2':(('deep',-30),),'6-3':(('deep',-31),('mach',-42)),'6-6':(('deep',-31),('mach',-38)),'6-7':(('deep',-30),),'6-8':(('deep',-31),),'6-9b':(('deep',-33),),'6-10a':(('muf',-31),('deep',-34)),'6-11b':(('air',-42),),'6-12':(('deep',-32),),'6-13a':(('deep',-31),),'6-14a':(('deep',-31),),'6-14b':(('deep',-31),),'7-1':(('deep',-31),('muf',-38)),'7-2':(('gon',-34),('muf',-40)),'7-3':(('gon',-34),('muf',-38)),'7-4':(('air',-42),('muf',-42)),'7-6':(('muf',-34),('air',-42)),'7-9b':(('muf',-36),),'7-12':(('sea',-30),('pour',-31),('wind',-42)),'7-13a':(('sea',-29),('wind',-40)),'7-13b':(('sea',-28),('wind',-40)),'7-13c':(('sea',-28),('wind',-40))}
nf=L//480+2;G={}
def seg(b,t0,t1,d):
    g=G.setdefault(b,np.zeros(nf));g[int(max(0,t0-T0)*100):int((t1-T0)*100)]=db(d)
for s in SH:
    pl=PL.get(s['id'],PL.get(s['cut'],()) if s['kind']!='図解' else FIG) or FIG
    if s['cut'][0] in '45' and s['kind']=='図解': pl=tuple(pl)+(('gon',-38),)
    for b,d in pl: seg(b,s['t'],s['t']+s['d'],d)
AB=lambda c,o=0.:CU[c]['t']+o
SHT={s['id']:s for s in SH}; at=lambda i,o=0.:SHT[i]['t']+o
# 途中で変わるところ: 水に入る、機械が止まる、灯りが消える
seg('sea',at('1-4a'),at('1-4a',1.85),-27);seg('muf',at('1-4a'),at('1-4a',3.5),-90);seg('deep',at('1-4a'),at('1-4a',3.5),-90);seg('muf',at('1-4a',3.5),at('1-4a',10.4),-36);seg('deep',at('1-4a',3.5),at('1-4a',10.4),-33)
seg('storm',at('2-8b'),at('2-8b',.85),-26);seg('rain',at('2-8b'),at('2-8b',.85),-34);seg('muf',at('2-8b'),at('2-8b',.85),-60)
seg('mach',at('4-7'),at('4-7',1.6),-30);seg('mach',at('4-7',2.75),at('4-7',9.45),-39)
seg('press',at('6-9b',.4),at('6-9b',3.87),-40);seg('gon',at('6-8',.3),at('6-8',9.),-41)
seg('air',at('2-11',9.1),at('2-11',11.3),-46);seg('deep',at('6-14b',7.3),at('6-14b',8.7),-38);seg('deep',at('7-1',2.9),at('7-1',5.2),-90);seg('muf',at('7-1'),at('7-1',5.2),-90);seg('deep',at('7-1',5.2),at('7-1',12.96),-36)
seg('gon',at('6-1'),at('6-1',.85),-34);seg('deep',at('6-1'),at('6-1',.85),-31);seg('deep',at('6-1',.85),at('6-1',3.0),-43);seg('deep',at('6-1',3.0),at('6-1',6.0),-90);seg('deep',at('6-1',6.0),at('6-1',12.5),-44)
A=np.zeros((2,L),np.float32); q=np.arange(L)%N
for k,g in G.items():
    b=B_(k);gg=up(smooth(g[:nf],37)*(1-.30*np.pad(duck,(0,max(0,nf-len(duck))))[:nf]))
    for s in(0,1): A[s]+=b[s][q]*gg
    print('場所の音',k,flush=True)
# ---- 和音 ----
CH=dict(Dm=(38,45,50,57,62,65),Ds=(38,45,50,57,62),Bb=(34,41,50,53,62),F=(41,48,53,57,65),C=(36,43,52,55,60),Gm=(31,43,50,58,62),Am=(33,45,52,57,60),As=(33,45,50,57,64),A=(33,45,52,57,61),D=(38,45,54,57,62,66),DD=(26,38,45),D5=(38,45,50))
PG={'1-1':('Ds',-33),'1-2':('Bb',-32),'1-3':('F',-31),'1-4':('Dm',-29),'1-5':('Bb',-30),'1-6':('F',-31),'1-7':('C',-32),'1-8':('Gm',-32),'1-9':('As',-28.5),'2-1':('Ds',-32),'2-2':('F',-34),'2-3':('F',-32),'2-4':('C',-32),'2-5':('Dm',-31),'2-6':('Bb',-31),'2-7':('Gm',-32),'2-8':('DD',-30),'2-9':('Bb',-32),'2-10':('C',-31),'2-11':('Ds',-33),'3-1':('F',-31),'3-2':('C',-32),'3-3':('Bb',-31),'3-4':('Gm',-32),'3-5':('F',-32),'3-6':('DD',-30),'3-7':('Dm',-32),'3-8':('Bb',-32),'3-9':('Gm',-30),'3-10':('A',-32),'3-11':('DD',-28),'3-12':('Ds',-30),'4-1':('DD',-31),'4-2':('Dm',-32),'4-3':('Bb',-32),'4-4':('D5',-32),'4-5':('F',-32),'4-6':('C',-33),'4-7':('Gm',-32),'4-8':('Bb',-29),'4-9':('F',-32),'4-10':('Ds',-32),'5-1':('DD',-31),'5-2':('F',-31),'5-3':('DD',-29),'5-4':('D5',-32),'5-5':('Gm',-32),'5-6':('Bb',-32),'5-7':('Ds',-33),'5-8':('Gm',-32),'5-9':('As',-29.5),'6-2':('DD',-30),'6-3':('Bb',-29),'6-4':('F',-32),'6-5':('C',-32),'6-6':('Gm',-32),'6-7':('D5',-33),'6-8':('Dm',-31),'6-9':('DD',-32),'6-10':('Bb',-32),'6-11':('F',-32),'6-12':('Gm',-32),'6-13':('As',-32),'6-14':('Ds',-32),'7-1':('Bb',-27),'7-2':('F',-31),'7-3':('C',-31),'7-4':('Dm',-32),'7-5':('Bb',-32),'7-6':('F',-28.5),'7-7':('Gm',-32),'7-8':('Bb',-32),'7-9':('C',-31),'7-10':('Dm',-32),'7-11':('Bb',-32),'7-12':('F',-31),'7-12b':('C',-32)}
EV=[]                                     # (始まり, 終わり, 和音, dB, 立ち上がり, 消える)
for c in TL['cuts']:
    if c['id'] in PG and c['id'][:2]!='6-': n,d=PG[c['id']];EV.append([c['t'],c['t']+c['d'],n,d,1.6,2.4])
def mod(i,**k):
    for e_ in EV:
        if abs(e_[0]-CU[i]['t'])<.01: [e_.__setitem__({'t0':0,'t1':1,'n':2,'d':3,'a':4,'r':5}[q_],v) for q_,v in k.items()]
mod('1-4',t0=AB('1-4',4.6),a=3.6);mod('2-8',t0=AB('2-8',3.2),a=2.5);mod('2-11',t1=AB('2-11',8.95),r=.35);mod('3-12',a=4.);mod('4-7',t0=AB('4-7',2.7));mod('5-9',t1=AB('6-1',-.6),r=1.5);mod('7-1',t0=AB('7-1',7.2),a=5.);mod('1-9',a=5.);mod('7-6',a=3.)
t=AB('7-13');EV+=[[t+.6,t+5.0,'Dm',-31,2.,2.],[t+4.8,t+8.6,'Bb',-31,1.6,2.4],[t+8.4,t+13.2,'C',-34,1.6,2.6]]
@njit(parallel=True,fastmath=True,cache=True)
def _osc(O,i0,n,f,g,ph,a,r,lfo,lp):
    """O(2,L)へ、音を足す。f(m,2) g(m) ph(m,2)"""
    for s in prange(2):
        for j in range(len(g)):
            w=2*math.pi*f[j,s]/48000;c=math.cos(w);d=math.sin(w);x=math.cos(ph[j,s]);y=math.sin(ph[j,s]);lw=2*math.pi*lfo[j]/48000
            for k in range(n):
                if i0+k>=O.shape[1]: break
                e=min(1.,k/a)*min(1.,(n-k)/r); e=math.sin(e*1.5707963)**2; O[s,i0+k]+=g[j]*e*y*(.80+.20*math.sin(lw*k+lp[j])); z=x*c-y*d;y=x*d+y*c;x=z
PD=np.zeros((2,L),np.float32);r=rng(5)
for a0,a1,n,d,at_,re_ in EV:
    fs=[];gs=[]
    for q_,m in enumerate(CH[n]):
        f=440*2**((m-69)/12);g=(1,.75,.42,.28,.14,.10)[q_]
        for dt in(-.13,.11):
            for h,hg in((1,1),(2,.32),(3,.12),(4,.05)): fs.append((f*h+dt,f*h+dt*1.4));gs.append(g*hg)
    gs=np.array(gs);gs*=db(d)/np.sqrt((gs**2).sum()/2*.66);n_=int((a1-a0+re_)*SR);_osc(PD,max(0,int((a0-T0)*SR)),n_,np.array(fs),gs,r.uniform(0,6.28,(len(gs),2)),at_*SR,re_*SR*1.3,r.uniform(.05,.14,len(gs)),r.uniform(0,6.28,len(gs)))
print('和音',flush=True)
# ---- 場面の音 ----
E=np.zeros((2,L),np.float32);RV=np.zeros((2,L),np.float32)
def put(t,x,d,p=.5,rv=.25):
    o=int((t-T0)*SR);x=np.asarray(x,np.float32);x=np.stack([x*(1-p),x*p])*1.414 if x.ndim==1 else x;a=max(0,-o);n=min(x.shape[1],L-o)
    if n<=a: return
    E[:,o+a:o+n]+=x[:,a:n]*db(d);RV[:,o+a:o+n]+=x[:,a:n]*db(d)*rv
ts=lambda d:np.arange(int(d*SR))/SR
def nz(d,lo,hi,seed,pink=.6): n=int(d*SR);F=np.fft.rfft(rng(seed).normal(0,1,n));f=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(F/np.sqrt(1+(f/hi)**6)*(f/lo)**2/(1+(f/lo)**2)/np.maximum(f,20)**(pink/2),n);return x/x.std()
def boom(t,d=-20,f=44,p=.5): q=ts(3.2);put(t,np.sin(2*np.pi*(f*q+6*(1-np.exp(-q*5))))*np.exp(-q*1.3)*np.minimum(1,q*40)*np.minimum(1,(3.2-q)*3),d,p,.4)
def plunge(t,d=0.):
    for s in(0,1): q=ts(4.);x=nz(4.,120,3800,300+s,.8)*10**(np.interp(q,(0,.10,.22,.6,1.5,3.9),(-60,-13,-17,-26,-40,-75))/20);y=np.zeros((2,len(q)));y[s]=x;put(t-.10,y,d,rv=.15)
    q=ts(2.5);put(t,np.sin(2*np.pi*(38*q+9*(1-np.exp(-q*9))))*np.exp(-q*2.4)*np.minimum(1,q*150),-14+d,.5,.2);bub(t+.05,320,1.25,5.2,d)
def bub(t,n,tau,mx,d=0.,lo=330,hi=1500,seed=5):
    r=rng(seed)
    for _ in range(n):
        u=r.exponential(tau)
        if u>mx: continue
        f=r.uniform(lo,hi)*(1-.09*min(u,5));w=r.uniform(.018,.075);q=ts(w*5);put(t+u,np.sin(2*np.pi*(f*q+f*r.uniform(1.5,5)*q*q))*np.exp(-q/w)*np.minimum(1,q*900),r.uniform(-36,-23)-4.2*u/max(tau,1)+d,r.uniform(.15,.85),.12)
def thud(t,d=-20,f=60,p=.5,seed=1): q=ts(.9);put(t,(np.sin(2*np.pi*f*q)*np.exp(-q*9)+.30*nz(.9,30,260,seed)*np.exp(-q*12))*np.minimum(1,q*400),d,p,.5)
def click(t,d=-30,p=.5,seed=2): q=ts(.12);put(t,(nz(.12,900,5200,seed)*np.exp(-q*160)+.7*np.sin(2*np.pi*420*q)*np.exp(-q*70))*np.minimum(1,q*3000),d,p,.45)
def creak(t,dur,d=-32,f0=260,p=.5,seed=3):
    r=rng(seed);n=int(dur*SR);x=np.zeros(n);k=0
    while k<n: x[int(k)]=r.uniform(.4,1);u=k/n;k+=SR/(14+34*math.sin(math.pi*u)**2*r.uniform(.6,1.4)+4)
    F=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR);H=0
    for m,w_ in((1,14),(1.63,20),(2.41,30),(3.9,55)): H=H+1/(1+1j*(f-f0*m)/w_)/(m**.7)
    y=np.fft.irfft(F*H,n)*np.sin(np.pi*np.arange(n)/n)**.7;put(t,y/(np.abs(y).max()+1e-9)*2.2,d,p,.9)
def whoosh(t,dur,d=-26,lo=200,hi=1400,seed=4,p0=.2,p1=.8): q=ts(dur);x=nz(dur,lo,hi,seed)*np.sin(np.pi*q/dur)**2.2;u=q/dur*(p1-p0)+p0;put(t,np.stack([x*(1-u),x*u])*1.4,d,rv=.25)
def drip(t,d=-34,f=1050,p=.5): q=ts(.16);put(t,np.sin(2*np.pi*(f*q+f*3.2*q*q))*np.exp(-q*42)*np.minimum(1,q*1500),d,p,1.6)
def chime(t,ns=(81,86),d=-34,gap=.22):
    for j,m in enumerate(ns): q=ts(1.8);f=440*2**((m-69)/12);put(t+j*gap,(np.sin(2*np.pi*f*q)+.18*np.sin(2*np.pi*2*f*q))*np.exp(-q*3.2)*np.minimum(1,q*300),d,.5,.9)
def piano(t,m,d=-27,p=.5,dur=5.):
    q=ts(dur);f=440*2**((m-69)/12);x=0
    for h in range(1,9): fh=f*h*math.sqrt(1+.0004*h*h);x=x+(.95/h**1.55)*np.sin(2*np.pi*fh*q+h)*np.exp(-q*(.55+.42*h*(m/60)**1.6))
    x=x*np.minimum(1,q*140)+.05*nz(dur,300,1600,int(m)*7)*np.exp(-q*45);put(t,x*np.minimum(1,(dur-q)*2),d,p,1.1)
def spin(t,dur,f0,f1,d,p=.5):
    q=ts(dur);ph=2*np.pi*np.cumsum(f0+(f1-f0)*(q/dur)**.6)/SR;put(t,(np.sin(ph)+.6*np.sin(2*ph)+.35*np.sin(3*ph)+.2*np.sin(4*ph))*np.minimum(1,q*12)*(1-q/dur)**1.2,d,p,.35)
# 章の頭の、低いひと打ち
for c,d in(('2-1',-25),('3-1',-25),('4-1',-23),('5-1',-23),('7-1',-24)): boom(AB(c,.05),d)
# 1章
def bow(t,m,dur,d,p=.5):
    q=ts(dur+1.6);f=440*2**((m-69)/12);v=np.minimum(1,np.maximum(0,q-.5)/.9)*.0035*np.sin(2*np.pi*4.7*q);ph=2*np.pi*f*np.cumsum(1+v)/SR;x=0
    for h in range(1,13): x=x+h**-1.25*(1 if h%2 else .8)*np.exp(-(f*h/1500)**2)*np.sin(h*ph+h*.7)
    x=x+.035*nz(dur+1.6,300,1800,int(m)*3)*.5;e_=np.sin(np.minimum(1,q/.75)*np.pi/2)**2*np.sin(np.clip((dur+1.6-q)/1.7,0,1)*np.pi/2)**2;put(t,x*e_,d,p,.8)
def gull(t,n,d,p,seed=7,f0=880):
    r=rng(seed)
    for j in range(n):
        w=r.uniform(.30,.40);q=ts(w);u=q/w;f=f0*(1+.05*r.normal())*(.80+.52*np.sin(np.pi*np.clip(u*.92+.06,0,1))**.7);ph=2*np.pi*np.cumsum(f)/SR;x=sum(a*np.sin((h+1)*ph) for h,a in enumerate((.7,1.,.55,.32,.14,.07)))*(1+.22*np.sin(2*np.pi*47*q))*np.sin(np.pi*u)**.6;put(t+j*.43+r.uniform(-.03,.03),x,d-1.6*j,p,1.3)
def breath(t,w,d,inh):
    q=ts(w);u=q/w;a=nz(w,260 if inh else 170,1900 if inh else 950,71 if inh else 72,.7)+.5*nz(w,700 if inh else 380,900 if inh else 520,73,.2);e_=(np.sin(np.pi*u**1.35)**1.4 if inh else np.minimum(1,u*7)*(1-u)**1.5*(1+.15*np.sin(2*np.pi*3*q)));put(t,a*e_,d,.5,.12)
TH=(0,7,8,7,3,5,2,0)                       # この作品の旋律(ニ短調): レ ラ シ♭ ラ ファ ソ ミ レ
def dunk(t):                                # 波の音が、水に沈んで消える
    for s in(0,1): q=ts(.75);x=nz(.75,90,1500,310+s,1.)*np.minimum(1,q*30)*np.exp(-q*7.5)*np.clip((.75-q)*6,0,1);y=np.zeros((2,len(q)));y[s]=x;put(t,y,-17,rv=0)
    q=ts(.7);put(t,np.sin(2*np.pi*(40*q+4*(1-np.exp(-q*9))))*np.exp(-q*6)*np.minimum(1,q*120)*np.clip((.7-q)*6,0,1),-17,.5,0)
dunk(at('1-4a',1.86))
for t,k,w in((3.35,0,3.0),(5.6,1,2.6),(7.6,2,2.4),(9.6,3,2.4),(11.6,4,1.9),(13.2,5,1.9),(14.8,6,1.9),(16.4,7,3.2)): bow(at('1-4a',t),38+TH[k],w,-25 if t<7 else -31.5);bow(at('1-4a',t+.05),50+TH[k],w,-33 if t<7 else -38,.42)
gull(at('1-1',1.0),4,-46,.22,7,860);gull(at('1-1',4.4),3,-49,.70,8,930);gull(at('7-13a',2.0),4,-45,.75,9,880);gull(at('7-13b',3.2),3,-48,.30,10,820);gull(at('7-13c',2.6),3,-48,.62,11,900)
whoosh(at('1-5b',.15),1.5,-33,150,900,41,.3,.6);thud(at('1-5b',.12),-33,120,.4)
for k in range(16): click(at('1-9',4.9+4.2*(k/16)**.85),-41,.25+.5*((k*7)%16)/16,60+k)
# 2章
creak(at('2-1',1.7),2.1,-33,210,.35,31);creak(at('2-1',4.6),1.6,-36,260,.62,32);
for k,(o,f) in enumerate(((.5,1150),(1.7,980),(2.6,1240),(6.6,1060))): drip(at('2-2',o),-36,f,.3+.13*k)
q_=at('2-2',4.16);bub(q_-.75,34,.35,.9,4,420,1300,21);thud(q_,-27,95,.5,22);whoosh(q_-.03,.5,-27,500,5000,23,.45,.55);whoosh(at('2-2',5.30),.7,-25,400,4500,24,.45,.55);thud(at('2-2',5.30),-25,80,.5,25);bub(at('2-2',5.33),60,.5,2.,4,400,1400,26)
bub(at('2-5',.3),260,3.2,6.2,-1,240,1000,27);thud(at('2-8a',1.2),-24,46,.4,28);whoosh(at('2-8a',.9),1.9,-26,120,2600,29,.2,.7);whoosh(at('2-8b',-.6),1.6,-25,120,2600,30,.7,.3);plunge(at('2-8b',.88),-7)
creak(at('2-10',3.2),2.4,-34,150,.45,33);bub(at('2-10',5.0),160,2.,3.8,-2,200,700,34);click(at('2-11',8.95),-27,.4,35)
# 3章
for k in range(5): whoosh(at('3-6',.55+.86*k),.75,-31,110,700,36+k,.4,.6)
for o,d in((1.5,-26),(3.3,-25),(5.0,-24)): thud(at('3-11',o),d,48,.45,40);creak(at('3-11',o-.25),1.5,-28,130+30*o,.55,int(o*10))
for k in range(18): click(at('3-12',3.55+4.2*(k/18)),-39,.3+.4*((k*5)%18)/18,80+k)
chime(at('3-12',8.3));whoosh(at('3-12',8.55),1.1,-34,200,1200,43,.5,.5)
# 4章: 列車とすれ違う
t=at('4-3a');q=ts(6.4);u=np.interp(q,(0,1.2,2.2,2.7,4.9,5.5,6.4),(0,.18,.7,1,.95,.35,0))
for s in(0,1): y=np.zeros((2,len(q)));y[s]=(nz(6.4,45,420,90+s,1.)*.9+.55*nz(6.4,350,2600,92+s,.8)*u)*u*(1.15 if s==0 else .75);put(t,y,-28.5,rv=.5)
for k in range(4):
    for w_ in(-3.6,-2.4,2.6,3.8): o=(38.5+5.2+k*10.6+w_)/13.4-.12; thud(t+o,-31-(3 if w_ in(-2.4,3.8) else 0),88,.28,95+k)
whoosh(at('4-4b',.75),1.2,-38,300,1800,44,.5,.7)
for o,p in((.55,.3),(1.05,.55),(1.55,.7)): spin(at('4-7',o),1.5,118,16,-31,p);click(at('4-7',o),-31,p,int(o*100))
thud(at('3-5b',1.0),-35,95)   # 手のひらが窓に触れる
spin(at('4-7',2.55),2.2,30,30,-60);thud(at('4-7',2.62),-32,70);click(at('4-7',2.55),-31,.5,101)
for k in range(10): click(at('4-8',1.0+.5*k),-42,.5+.03*k,110+k)
# 5章
thud(at('5-4',3.4),-27,52,.5,50);creak(at('5-4',2.3),1.3,-37,300,.5,51)
# 6章
q=ts(1.1);put(at('6-1',3.0),(np.sin(2*np.pi*(41*q+1.5*(1-np.exp(-q*14))))*np.exp(-q*5.5)+.22*nz(1.1,30,190,60)*np.exp(-q*8))*np.minimum(1,q*200)*np.clip((1.1-q)*5,0,1),-15.5,.5,.12)
breath(at('6-1',9.75),1.15,-37,True);breath(at('6-1',11.10),1.5,-38,False)
thud(at('6-8',8.45),-25,50,.5,63);whoosh(at('6-8',8.4),1.8,-34,80,600,64,.45,.6)
creak(at('6-9b',2.5),1.3,-38,340,.5,65)
plunge(at('6-10a',.95),-6);thud(at('6-14b',6.54),-30,45,.5,67)
for k in range(5): click(at('6-14b',6.54+.17*k),-37,.3+.1*k,120+k)
# 7章: 上がっていく。登場と同じ旋律を、高く細いピアノで
bub(at('7-1',5.0),70,1.9,6.5,-6,520,1700,74)
for k,n in enumerate(TH): piano(at('7-1',7.0+1.72*k),74+n,-32.5 if k else -30.5,.52+.012*n,6.)
for k,(o,n) in enumerate(((.7,0),(2.4,7),(4.1,8),(5.8,7),(7.5,3),(9.3,5),(11.3,4),(13.6,0))): piano(AB('7-13',o),74+n,-31+.3*k*(k<6),.5+.01*n,6.);(k in(0,3,5) and piano(AB('7-13',o),50+(0,0,0,5,0,-2)[k],-36,.45,6.))
piano(AB('7-13',13.62),62,-36,.45,4.5)
q=ts(11.);y=np.stack([nz(11.,70,600,130+s,1.)*np.interp(q,(0,9.5,10.6,11),(0,1,.8,0))**2 for s in(0,1)]);put(at('7-1',2.),y,-29,rv=.3)
for t,m,d in((AB('1-3',.5),69,-31),(AB('1-3',2.9),65,-32),(AB('1-7',.4),67,-32),(AB('1-9',5.2),69,-28),(AB('1-9',6.4),74,-28),(AB('1-9',8.0),76,-29),(AB('2-3',.4),72,-33),(AB('2-9',.5),70,-33),(AB('3-3',3.),74,-33),(AB('3-12',4.0),69,-30),(AB('3-12',5.6),74,-30),(AB('3-12',10.4),77,-30),(AB('4-8',3.6),74,-29),(AB('4-8',5.0),70,-30),(AB('5-2',4.4),72,-32),(AB('5-9',7.3),64,-31),(AB('7-6',.5),72,-31),(AB('7-6',6.6),77,-32),(AB('7-9',7.),72,-33),(AB('7-11',9.8),70,-33)): piano(t,m,d,.5+.012*(m-69))
print('場面の音',flush=True)
# ---- 響き ----
from scipy.signal import fftconvolve
q=ts(3.6);IR=np.stack([nz(3.6,130,3600,200+s,.9)*np.exp(-q*1.75)*np.minimum(1,q*60) for s in(0,1)]);IR/=np.sqrt((IR**2).sum(1,keepdims=True))
RV+=PD*.18
for s in(0,1): E[s]+=(fftconvolve(RV[s],IR[s].astype(np.float32),'full')[:L]*.55).astype(np.float32)
dk=up(np.pad(duck,(0,nf-len(duck)))[:nf]) if len(duck)<nf else up(duck[:nf]); PD*=(1-.38*dk); E*=(1-.20*dk)
fd=np.ones(L,np.float32);k=int(1.2*SR);fd[-k:]=np.linspace(1,0,k)**1.5;k=int(.25*SR);fd[:k]*=np.linspace(0,1,k)
gt=np.ones(L,np.float32);i0=int((AB('6-9',7.37)-T0)*SR);i1=int((CU['6-10']['t']-T0)*SR);k=int(.04*SR);gt[i0:i1]=0;gt[i0-k:i0]=np.linspace(1,0,k);k=int(.3*SR);gt[i1:i1+k]=np.linspace(0,1,k)
for a_,b_ in((AB('1-4',2.55),AB('1-4',3.3)),(AB('6-1',4.0),AB('6-1',6.0)),(AB('7-1',3.0),AB('7-1',5.0))): u=np.arange(L)/SR+T0;gt=gt*(1-np.clip((u-a_+.12)/.12,0,1)*np.clip((b_+.1-u)/.1,0,1))   # 無音
CR=np.zeros((2,L),np.float32);q=ts(.42);x=(nz(.42,900,8500,66,.15)*np.exp(-q*85)*1.7+.55*nz(.42,1800,9000,68,.1)*np.exp(-np.maximum(q-.05,0)*60)*(q>.05)*.6+.8*np.sin(2*np.pi*165*q)*np.exp(-q*26))*np.minimum(1,q*5000)*np.clip((.42-q)*8,0,1);o=int((AB('6-9',8.38)-T0)*SR);CR[:,o:o+len(q)]=x.astype(np.float32)*db(-19)
M=(A*.95+PD+E)*gt*fd+CR; res=dict(声=vo,場所=A[0],和音=PD[0],場面=E[0]); v=dk>.5
for k,x in res.items(): print(k,'声のある所',round(20*np.log10(np.sqrt((x[v]**2).mean())+1e-9),1),'ない所',round(20*np.log10(np.sqrt((x[~v]**2).mean())+1e-9),1))
# 冒頭と同じ大きさにそろえる
def wrd(p): w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).T/32768.
a=wrd('/mnt/user-data/uploads/冒頭/作業/mix_raw.wav');b=wrd(B+'pc/mix_film.wav');g=np.sqrt((b[:,24*SR:]**2).mean()/(a[:,24*SR:]**2).mean());print('冒頭のゲイン',round(20*np.log10(g),2))
O=(M+vo)*g; pk=np.abs(O).max(); O=np.where(np.abs(O)>.62,np.sign(O)*(.62+.17*np.tanh((np.abs(O)-.62)/.17)),O); print('最大',round(float(pk),3)); O=np.concatenate([b,O],1); save(B+'snd/mix.wav',O); save(B+'snd/bed.wav',np.concatenate([b*0,M*g],1)); print('長さ',O.shape[1]/SR)
