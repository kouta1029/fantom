import numpy as np,json,wave,sys,math
sys.path.insert(0,'scripts')
from script import C
T=json.load(open('audio/timing.json',encoding='utf8'));SR=48000;ID=[c['id'] for c in C];N={i:round(T[i]['dur']*24) for i in ID};ST={};n=0
for i in ID:ST[i]=n/24;n+=N[i]
TT=n/24;L=int(round(TT*SR));t=np.arange(L,dtype=np.float32)/SR
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float64)/32768;s=w.getframerate();m=int(len(a)*SR/s);F=np.fft.rfft(a);G=np.zeros(m//2+1,complex);q=min(len(F),len(G));G[:q]=F[:q];return np.fft.irfft(G,m)*m/len(a)
V=np.zeros(L,np.float32)
for i in ID:
    if not T[i]['cl']:continue
    a=rd(f'audio/n{i}.wav');o=int((ST[i]+T[i]['lead'])*SR);b=min(L,o+len(a));V[o:b]+=a[:b-o]
def loop(lo,hi,seed,sec=24):   # つなぎ目のない雑音
    m=sec*SR;F=np.fft.rfft(np.random.default_rng(seed).normal(0,1,m));f=np.fft.rfftfreq(m,1/SR);g=1/np.sqrt(1+(f/hi)**4)*(f/lo)**2/(1+(f/lo)**2)/np.sqrt(np.maximum(f,30)/200);x=np.fft.irfft(F*g,m);x=(x/np.std(x)).astype(np.float32);return np.tile(x,L//m+1)[:L]
def env(p):
    x,y=zip(*p);k=np.arange(0,TT+.02,.01);e=10**(np.interp(k,x,y)/20);return np.interp(t,k,e).astype(np.float32)
CS=[0.]+[ST[f'{c}-1'] for c in range(2,9)]+[TT];Q=ST['1-1']   # Q: 台詞のない冒頭の長さ
# 章ごとに色の違う、低く持続する和音
CH={1:[(38,45,50,57,62),(34,41,50,53,62),(31,43,50,58,62),(33,45,50,57,64)],2:[(36,43,52,55,62),(41,48,53,57,64),(38,45,53,57,60),(43,50,55,59,62)],3:[(38,45,54,57,64),(43,50,55,59,66),(35,47,54,57,62),(40,47,55,59,62)],4:[(33,45,52,57,60),(41,48,53,57,60),(38,45,53,57,62),(40,47,52,56,59)],5:[(41,48,55,57,64),(36,43,52,55,62),(38,45,53,57,64),(34,46,53,58,62)],6:[(31,43,50,55,58),(34,41,46,53,58),(33,40,45,52,57),(29,41,48,53,56)],7:[(38,45,50,53,57),(36,43,48,55,60),(34,46,53,58,62),(33,45,52,57,61)],8:[(38,45,54,57,62),(43,50,55,59,64),(35,47,54,59,62),(43,50,57,59,62)]}
r=np.random.default_rng(11);P=16.4;B=np.zeros((2,L),np.float32);K=np.zeros((2,L),np.float32)
for j in range(int(TT/P)+2):
    c=j*P;ch=next(k for k in range(1,9) if c<CS[k] or k==8);cd=CH[ch][j%4];a=max(0,int((c-P)*SR));b=min(L,int((c+P)*SR))
    if b<=a:continue
    tt=np.arange(a,b)/SR;e=np.clip(1-np.abs(tt-c)/P,0,1);e=np.sin(e*np.pi/2)**2
    if j==0:e=np.cos(np.clip(tt/P,0,1)*np.pi/2)**2
    for q,m in enumerate(cd):
        f=440*2**((m-69)/12);g=(1,.75,.42,.28,.12)[q]
        for s in(0,1):
            for d in(-.13,.11):
                ph=r.uniform(0,6.28);lf=1+.25*np.sin(2*np.pi*tt*r.uniform(.05,.12)+ph)
                for h,hg in((1,1),(2,.32),(3,.12),(4,.05)):B[s,a:b]+=(e*g*hg*lf*np.sin(2*np.pi*((f*h+d*(1+s*.4))*tt)+ph*h)).astype(np.float32)
    if ch!=6:   # まばらな減衰音で動きをつける
        for u,m in((-4.1,cd[3]+12),(0.,cd[4]+12),(4.1,cd[2]+12),(8.2,cd[4]+(12 if j%2 else 7))):
            x=c+u;o=int(x*SR)
            if x<0 or o>=L or r.random()<.25:continue
            z=np.arange(min(L-o,7*SR))/SR;f=440*2**((m-69)/12);y=sum(hg*np.sin(2*np.pi*f*h*z)*np.exp(-z*(.8+.7*h)) for h,hg in((1,1),(2,.35),(3,.12),(5,.03)))*np.minimum(1,z*60);p=r.uniform(.35,.65);K[0,o:o+len(z)]+=y*(1-p);K[1,o:o+len(z)]+=y*p
B/=np.std(B[:,SR*20:SR*60]);B+=K*.95;del K
air=[loop(60,300,s) for s in(21,22)];B[0]+=.10*air[0];B[1]+=.10*air[1];del air
g=[(0,-60),(2.5,-33),(5.3,-27),(9,-25.5),(Q-1.5,-23.5),(Q-.3,-26),(Q+1.2,-31)]
for c in range(1,9):
    s=CS[c-1]
    if c>1:g+=[(s-1.6,-36),(s-.1,-37),(s+.9,-28.5),(s+2.6,-32)]
    g+=[(CS[c]-1.7,-32.5)] if c<8 else []
q=ST['5-13'];g=[p for p in g if not q-1.5<p[0]<q+T['5-13']['dur']]+[(q-1.5,-32.5),(q+1,-45),(q+T['5-13']['dur']-.5,-46)]
q=ST['8-9'];E=q+T['8-9']['end'];g+=[(q-1,-32),(q+1,-31),(E,-31),(E+1.4,-27),(TT-2.4,-29),(TT-.1,-80),(TT,-80)]
g=env(sorted(g))
def win(sc,lev,f0=.5):   # sc(場面名,引数,カットid)がTrueの区間だけ鳴らす
    e=np.full(int(TT*100)+3,-90.)
    for c in C:
        i=c['id'];s=T[i]['st'];o=[]
        for k,_,_,_ in c['shots']:
            m=int(k);o.append(0 if k==0 else s[m]+((s[m+1] if m+1<len(s) else T[i]['end'])-s[m])*(k-m)-.12)
        o.append(T[i]['dur'])
        for (k,nm,_,kw),a,b in zip(c['shots'],o,o[1:]):
            if sc(nm,kw,i):e[int((ST[i]+a)*100):int((ST[i]+b)*100)]=lev
    a=10**(e/20);w=int(f0*100);a=np.convolve(np.pad(a,(w//2,w-w//2-1),'edge'),np.ones(w)/w,'valid');return np.interp(t,np.arange(len(a))/100,a).astype(np.float32)
sea=[loop(120,1500,s) for s in(31,32)];mod=1+.45*np.sin(2*np.pi*t/7.3)+.25*np.sin(2*np.pi*t/4.1)
gs=win(lambda n,k,i:n in('sea','port','v01') or (n=='cond' and k.get('k')==2) or i=='3-1' and n=='title' or i=='7-1' and n=='title',-39)
gs+=env([(0,-60),(.6,-29),(1.3,-29),(2.4,-42),(3.4,-90),(Q+3.6,-90),(Q+4.5,-37),(Q+4.8,-37),(Q+5.3,-90),(TT,-90)])   # 冒頭、海へ降りたところ
ac=[loop(70,380,s) for s in(41,42)];ga=win(lambda n,k,i:n in('lab6','tester','spool','yarn','snap') or i=='4-1' and n=='title' or (n=='cond' and k.get('k',0)==0),-43,.3)
gs+=win(lambda n,k,i:n=='cargo',-41)
gc=win(lambda n,k,i:n=='cabin',-42,.6);cb=[loop(55,260,s) for s in(71,72)]
wi=[loop(90,520,s) for s in(51,52)];gw=win(lambda n,k,i:n=='storm',-36,.8)+env([(0,-90),(.9,-48),(2.7,-27),(3.6,-33),(4.6,-60),(5.4,-60),(6.3,-36),(7.3,-60),(8.4,-60),(9.3,-34),(10.4,-60),(11,-55),(11.65,-29),(12.4,-48),(13.3,-38),(14.6,-90),(TT,-90)])   # 風と、すれ違う音
vr=np.sqrt(np.mean(V[np.abs(V)>.01]**2));ref=vr/10**(-20/20)
O=np.stack([V/ref+B[s]*g*.56+sea[s]*mod*gs+ac[s]*ga+wi[s]*gw+cb[s]*gc for s in(0,1)]);del sea,ac,wi,cb
def boom(at,lev):
    o=int(at*SR);z=np.arange(min(L-o,6*SR))/SR;x=np.sin(2*np.pi*(44*z+6*(1-np.exp(-z*5))))*np.exp(-z*1.1)*np.minimum(1,z*18);O[:,o:o+len(z)]+=(x*10**(lev/20)).astype(np.float32)
boom(1.0,-27);boom(3.55,-25);boom(11.7,-21);boom(Q-.6,-25)
for c in range(2,9):boom(CS[c-1]+.1,-27)
boom(ST['4-7']+T['4-7']['st'][3]+.15,-25)
def thunder(at,lev,seed):
    o=int(at*SR);m=min(L-o,int(4.2*SR));z=np.arange(m)/SR
    for s in(0,1):x=loop(45,190,seed+s,6)[:m];O[s,o:o+m]+=(x*np.exp(-z*1.0)*np.minimum(1,z*9)*(1+.6*np.sin(z*9+s)*np.exp(-z))*10**(lev/20)).astype(np.float32)
s=ST['6-11'];thunder(s+1.9,-33,61);thunder(s+T['6-11']['st'][4]+.65,-27,63);thunder(s+T['6-11']['st'][4]+2.9,-32,65)
O*=.7/np.abs(O).max();w=wave.open('mix_raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((O.T*32767+np.random.default_rng(1).uniform(-.5,.5,O.T.shape)).astype('<i2').tobytes());w.close()
json.dump(dict(start=ST,total=TT,ch=CS),open('audio/starts.json','w'));print(TT,CS)
