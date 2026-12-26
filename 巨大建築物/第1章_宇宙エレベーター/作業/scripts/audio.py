import numpy as np,json,wave,sys
sys.path.insert(0,'作業/scripts')
import cuts
SR=48000;K=sorted(cuts.DUR);ST={};n=0
for k in K:ST[k]=n/24;n+=cuts.N[k]
T=n/24;L=int(round(T*SR));t=np.arange(L)/SR;r=np.random.default_rng(11)
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float64)/32768;s=w.getframerate();m=int(len(a)*SR/s);F=np.fft.rfft(a);G=np.zeros(m//2+1,complex);G[:len(F)]=F[:len(G)];return np.fft.irfft(G,m)*m/len(a)
V=np.zeros(L)
for k in K:
    a=rd(f'素材/c{k}/audio.wav' if k in('01','02') else f'作業/audio/n{k}.wav');o=int((ST[k]+{'01':.6,'02':0}.get(k,cuts.TM.get(k,{}).get('lead',0)))*SR);V[o:o+len(a)]+=a[:L-o]
def env(pts):x,y=zip(*pts);return np.interp(t,x,10**(np.array(y)/20))
def noise(lo,hi,seed):
    F=np.fft.rfft(np.random.default_rng(seed).normal(0,1,L));f=np.fft.rfftfreq(L,1/SR);g=1/np.sqrt(1+(f/hi)**4)*(f/lo)**2/(1+(f/lo)**2)/np.sqrt(np.maximum(f,30)/200);x=np.fft.irfft(F*g,L);return x/np.std(x)
# 低く持続する和音 (ゆっくり交代)
ch=[(38,45,50,57,62),(34,41,50,53,62),(31,43,50,58,62),(33,45,50,57,64)];P=17.7;B=np.zeros((2,L))
for j in range(int(T/P)+2):
    c=(j)*P;e=np.clip(1-np.abs(t-c)/P,0,1);e=np.sin(e*np.pi/2)**2 if j else np.where(t<P,np.cos(t/P*np.pi/2)**2,0)
    i=np.nonzero(e>1e-5)[0]
    if not len(i):continue
    a,b=i[0],i[-1]+1;tt=t[a:b]
    for q,m in enumerate(ch[j%4]):
        f=440*2**((m-69)/12);g=(1,.75,.42,.28,.12)[q]
        for s in(0,1):
            for d in(-.13,.11):
                ph=r.uniform(0,6.28);lf=1+.25*np.sin(2*np.pi*tt*r.uniform(.05,.12)+ph)
                for h,hg in((1,1),(2,.32),(3,.12),(4,.05)):B[s,a:b]+=e[a:b]*g*hg*lf*np.sin(2*np.pi*(f*h+d*(1+s*.4))*tt+ph*h)
B/=np.std(B);B+=.10*np.stack([noise(60,300,21),noise(60,300,22)])
S=ST;ab=lambda k,x:S[k]+x
g=env([(0,-60),(2,-31),(ab('01',5.6),-31),(ab('01',6.1),-34),(ab('01',12.4),-34),(ab('01',13),-37),(ab('02',.6),-32),(ab('03',0),-32),(ab('03',11.6),-32),(ab('03',12.3),-39),(ab('04',0),-36),(ab('04',.8),-31),(ab('05',0),-31),(ab('05',3.4),-32),(ab('06',0),-33),(ab('06',1),-36),(ab('07',0),-36),(ab('07',1),-31),(ab('08',0),-32),(ab('08',4.5),-36),(ab('09',0),-36),(ab('09',1),-32),(ab('10',0),-32),(ab('10',6),-32),(T-2.2,-37),(T-.1,-80),(T,-80)])
# 冒頭と章の動きに合わせた低い響き
def boom(at,lev):
    i=int(at*SR);tt=t[:min(L-i,6*SR)];x=np.sin(2*np.pi*(44*tt+6*(1-np.exp(-tt*5))))*np.exp(-tt*1.1)*np.minimum(1,tt*18);return i,x*10**(lev/20)
sea=[noise(120,1500,s)*(1+.45*np.sin(2*np.pi*t/7.3+s)+.25*np.sin(2*np.pi*t/4.1+2*s)) for s in(31,32)]
gs=env([(0,-60),(.6,-37),(3,-38),(6.4,-90),(ab('04',0),-90),(ab('04',.3),-42),(ab('04',2.8),-43),(ab('04',4.4),-90),(ab('08',6),-90),(ab('08',8.2),-38),(ab('09',-.4),-38),(ab('09',0),-90),(ab('10',0),-90),(ab('10',.5),-38),(ab('10',6),-39),(ab('10',9.5),-52),(T-1,-90),(T,-90)])
ac=[noise(70,380,s)+.25*np.sin(2*np.pi*100*t) for s in(41,42)]
ga=env([(ab('06',0),-90),(ab('06',.4),-41),(ab('07',-.15),-41),(ab('07',0),-90),(T,-90)])
v=V*10**(0/20);vr=np.sqrt(np.mean(V[np.abs(V)>.01]**2));ref=vr/10**(-20/20)
O=np.stack([v/ref+B[s]*g*.56+sea[s]*gs+ac[s]*ga for s in(0,1)])
for at,lv in((0,-26),(ab('04',0),-30),(ab('07',0),-30),(ab('10',0),-30)):
    i,x=boom(at,lv);O[:,i:i+len(x)]+=x
O*=.7/np.abs(O).max()
w=wave.open('作業/mix_raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((O.T*32767+np.random.default_rng(1).uniform(-.5,.5,O.T.shape)).astype('<i2').tobytes());w.close()
json.dump(dict(start=ST,total=T),open('作業/audio/starts.json','w'));print(ST,T)
