"""仕上げの音量: 全体を持ち上げて、一瞬の大きい音だけを先読みで抑える。 master.py 入力 出力 持ち上げ(dB) 上限(dBTP)"""
import sys,wave,numpy as np
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d
src,dst,up,ceil=sys.argv[1],sys.argv[2],float(sys.argv[3]),10**(float(sys.argv[4])/20)
w=wave.open(src); SR=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).T.astype(np.float32)/32768*10**(up/20); L=a.shape[1]
g=np.ones(L,np.float32); C=20*SR; P=256; N=int(.006*SR)|1
for i in range(0,L,C):
    s=max(i-P,0); x=a[:,s:i+C+P]; pk=np.abs(resample_poly(x,4,1,axis=1)).max(0); pk=pk[:pk.size//4*4].reshape(-1,4).max(1); k=pk[i-s:i-s+min(C,L-i)]; g[i:i+k.size]=np.minimum(1,ceil/np.maximum(k,1e-6))
g=minimum_filter1d(g,2*N+1); g=uniform_filter1d(uniform_filter1d(g,N),N)      # 6ミリ秒前から、なめらかに下げて戻す
o=a*g; print('抑えた所',round(float((g<.999).mean()*100),2),'% 最大',round(float(-20*np.log10(g.min())),2),'dB')
w=wave.open(dst,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1).T*32767).round().astype('<i2').tobytes());w.close()
