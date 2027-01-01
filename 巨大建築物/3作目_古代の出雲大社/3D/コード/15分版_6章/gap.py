import numpy as np,sys
from scipy.signal import fftconvolve
B=np.load(sys.argv[1]); SR=48000; h=SR//10; n=B.shape[1]//h; e=10*np.log10((B[:,:n*h]**2).mean(0).reshape(n,h).mean(1)+1e-9)
s=np.convolve(e,np.ones(4)/4,'same'); d=np.abs(s[4:]-s[:-4]); print('0.4秒での変化 平均',round(d.mean(),1),'最大',round(d.max(),1),'6dB以上',int((d>6).sum()),'個所'); med=np.array([np.median(e[max(0,i-20):i+21]) for i in range(n)])
print('まわりより9dB以上落ちる時刻',[round(i/10,1) for i in range(n) if e[i]<med[i]-9]); print('5秒ごと',[round(10*np.log10((10**(e[i:i+50]/10)).mean()),1) for i in range(0,n,50)])
