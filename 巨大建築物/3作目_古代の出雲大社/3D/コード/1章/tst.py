import numpy as np,re
src=open('bgm1.py').read().split("va=I('高弦'")[0]; exec(src)
P=[('va',48,MS,'A4'),('vb',49,MS,'D2'),('tr',44,MS,'A3'),('ce',42,FL,'D4'),('ba',43,FL,'D2'),('ko',107,FL,'A4'),('ko2',107,FL,'D5'),('sh',77,FL,'A4'),('ha',46,MS,'A4'),('pz',45,MS,'D3'),('ch',52,MS,'A4'),('hr',60,MS,'D3'),('ti',47,MS,'D2'),('ta',116,FL,'A2')]
for n,pr,sf,no in P:
    i=I(n,pr,sf,0,.5,0); i.n(.1,1.8,no,80,0); y=i.render().mean(0); f0=440*2**((p(no)-69)/12); s=y[int(.35*SR):int(1.6*SR)]; F=np.abs(np.fft.rfft(s*np.hanning(len(s)),1<<19)); f=np.fft.rfftfreq(1<<19,1/SR)
    best=[]
    for h in(.5,1,2,3): b=(f>f0*h*.96)&(f<f0*h*1.04); k=np.argmax(F*b); best.append((h,round(1200*np.log2(f[k]/f0/h)),round(20*np.log10(F[k]/F.max()))))
    e=np.sqrt(np.convolve(y**2,np.ones(480)/480,'same')); at=np.argmax(e>.5*e.max())/SR-.1
    print(n,no,'ずれcent',best,'最大Hz',round(f[np.argmax(F)]),'立上り',round(at,3))
