import numpy as np,json,wave
SR=48000;TT=40.;L=int(TT*SR);t=np.arange(L)/SR;TE=2.93;R=np.random.default_rng
V=json.load(open('voice.json',encoding='utf8'));AT={'0-2':22.7,'0-3a':28.9,'0-3b':32.65,'0-3c':37.1}
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.;m=int(len(a)*SR/w.getframerate());F=np.fft.rfft(a);G=np.zeros(m//2+1,complex);q=min(len(F),len(G));G[:q]=F[:q];return np.fft.irfft(G,m)*m/len(a)
vo=np.zeros(L)
for k,a in AT.items():x=rd(f'../素材/n{k}.wav');o=int((a-.1)*SR);vo[o:o+len(x)]+=x[:L-o]
def band(lo,hi,seed,pink=1.):
    F=np.fft.rfft(R(seed).normal(0,1,L));f=np.fft.rfftfreq(L,1/SR);x=np.fft.irfft(F*1/np.sqrt(1+(f/hi)**6)*(f/lo)**2/(1+(f/lo)**2)/np.maximum(f,20)**(pink/2),L);return x/x.std()
def env(*p):x,y=zip(*p);return 10**(np.interp(t,x,y)/20)
O=np.zeros((2,L))
sw=[.55+.45*np.sin(2*np.pi*t/3.9+p)*np.sin(2*np.pi*t/7.1+1) for p in(0,.8)]
day=env((0,-60),(.25,-25),(1.5,-23),(2.75,-19),(2.93,-20),(3.02,-70),(40,-90));eve=env((0,-90),(25.98,-90),(26.05,-27),(28,-31),(31,-35),(32.8,-37),(33.6,-60),(40,-90))
for s in(0,1):
    O[s]+=(band(180,5200,10+s)*sw[s]+.55*band(1500,9500,20+s,.4)*np.clip(sw[1-s],0,1)**2)*(day+eve)          # 波
    O[s]+=band(120,3800,30+s,.8)*env((0,-90),(2.80,-90),(2.93,-12),(3.05,-15),(3.5,-24),(4.4,-38),(6,-70),(40,-90))   # 水に落ちる音
    O[s]+=band(60,420,40+s)*env((0,-90),(2.93,-90),(3.0,-16),(4,-22),(8,-30),(12,-34),(20,-35),(24,-41),(25,-80),(40,-90))      # こもった水
    O[s]+=band(26,95,50+s,.6)*env((0,-90),(2.9,-90),(3.2,-25),(7,-24),(12,-20),(17,-18.5),(20,-21),(22,-24),(24.3,-30),(24.9,-44),(25.9,-60),(26,-90),(40,-90))*(1+.28*np.sin(2*np.pi*t/5.3+s))   # 深いところの低い水の音
z=np.arange(int(2.5*SR))/SR;b=np.sin(2*np.pi*(38*z+9*(1-np.exp(-z*9))))*np.exp(-z*2.4)*np.minimum(1,z*150);o=int(TE*SR);O[:,o:o+len(b)]+=b*10**(-12/20)
r=R(5)                                   # 泡: 短い音の粒。だんだん減り、遠く低くなる
for _ in range(520):
    u=r.exponential(1.25);a=TE+.05+u
    if u>5.6:continue
    f=r.uniform(330,1500)*(1-.09*min(u,5));d=r.uniform(.018,.075);n=int(d*5*SR);q=np.arange(n)/SR;x=np.sin(2*np.pi*(f*q+f*r.uniform(1.5,5)*q*q))*np.exp(-q/d)*np.minimum(1,q*900);g=10**((r.uniform(-36,-23)-4.2*u)/20);p=r.uniform(.15,.85);o=int(a*SR);O[0,o:o+n]+=x*g*(1-p)*1.4;O[1,o:o+n]+=x*g*p*1.4
for k in range(12):                      # 灯りが落ちる、遠くの重い音
    a=22.1+2.35*(k/12+.04);n=int(.5*SR);q=np.arange(n)/SR;x=(np.sin(2*np.pi*(72+(k*7)%5*4)*q)*np.exp(-q*13)+.10*R(k).normal(0,1,n)*np.exp(-q*130))*np.minimum(1,q*800);o=int(a*SR);p=.5+.25*np.sin(k*2.1);O[0,o:o+n]+=x*10**(-26/20)*(1-p)*1.5;O[1,o:o+n]+=x*10**(-26/20)*p*1.5
B=np.zeros((2,L))                         # 26秒から、低く続く和音(1作目と同じ作り)
for c0,c1,cd in((25.95,33.4,(38,45,50,57,62)),(32.4,37.6,(34,41,50,53,62)),(36.6,41,(33,45,50,57,64))):
    e=np.clip((t-c0)/(1.0 if c0>26 else .35),0,1)*np.clip((c1-t)/1.,0,1);e=np.sin(e*np.pi/2)**2
    for q,m in enumerate(cd):
        f=440*2**((m-69)/12);g=(1,.75,.42,.28,.12)[q]
        for s in(0,1):
            for d in(-.13,.11):
                ph=r.uniform(0,6.28)
                for h,hg in((1,1),(2,.32),(3,.12),(4,.05)):B[s]+=e*g*hg*np.sin(2*np.pi*((f*h+d*(1+s*.4))*t)+ph*h)
B/=B[:,int(28*SR):int(31*SR)].std();O+=B*env((0,-90),(25.9,-90),(26.1,-27),(28.6,-27),(29,-31),(31.2,-30),(32.4,-32.5),(40,-32.5))
for a,g in((26.0,-19),(33.0,-27)):q=np.arange(int(3*SR))/SR;x=np.sin(2*np.pi*(44*q+6*(1-np.exp(-q*5))))*np.exp(-q*1.3)*np.minimum(1,q*40);o=int(a*SR);O[:,o:o+len(q)]+=x*10**(g/20)
vr=np.sqrt(np.mean(vo[np.abs(vo)>.01]**2));M=O*.9+vo/vr*10**(-20/20);k=int(.12*SR);M[:,-k:]*=np.linspace(1,0,k);M=np.tanh(M*1.0/.95)*.95;print('peak',abs(M).max())
w=wave.open('mix_raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(M,-1,1).T*32767).astype('<i2').tobytes());w.close()
