# 今の版の音(mix.wav)はそのまま。潜水艇とすれ違う所(12.95秒)に、低く小さい通過音だけを足して mix_film.wav にする
import numpy as np,wave
w=wave.open('mix.wav');SR=w.getframerate();n=w.getnframes();assert w.getnchannels()==2 and w.getsampwidth()==2;M=np.frombuffer(w.readframes(n),'<i2').reshape(-1,2).astype(float)/32768
t=np.arange(n)/SR;u=t-12.95;r=np.random.default_rng(77);F=np.fft.rfft(r.normal(0,1,n));f=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(F/np.sqrt(1+(f/260)**6)*(f/60)**2/(1+(f/60)**2),n);x/=x.std()
e=np.where(u<0,np.exp(u*2.6),np.exp(-u*2.0))*(np.abs(u)<2.4)*np.clip((2.4-np.abs(u))/.6,0,1);ph=2*np.pi*np.cumsum(74-13*np.tanh(u*3.2))/SR;hum=np.sin(ph)+.45*np.sin(2*ph)
s=(x*.6+hum*.8)*e*10**(-24/20);p=.5+.32*np.tanh(u*2.2);O=M+np.c_[s*(1-p),s*p]*1.4
print('元の最大',abs(M).max().round(3),'新しい最大',abs(O).max().round(3));a=(t>12.4)&(t<13.5);db=lambda q:20*np.log10(np.sqrt((q**2).mean()));print('すれ違いの音量 元',db(M[a]).round(1),'新',db(O[a]).round(1));b=(t<10.5)|(t>15.4);print('ほかの区間の差',abs(O[b]-M[b]).max())
v=wave.open('mix_film.wav','wb');v.setnchannels(2);v.setsampwidth(2);v.setframerate(SR);v.writeframes((np.clip(O,-1,1)*32768).round().clip(-32768,32767).astype('<i2').tobytes());v.close()
