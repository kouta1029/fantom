# 完成した動画の点検: 黒いコマ、止まったコマ、急な飛び、つなぎ目、深度計
import subprocess,sys,numpy as np;sys.path.insert(0,'scripts_film');from path import depth
p=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','scale=320:180','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True);A=np.frombuffer(p.stdout,np.uint8).reshape(-1,180,320).astype(float);L=A[:,:,60:].mean((1,2));D=np.r_[0,abs(np.diff(A,axis=0)).mean((1,2))]
print('コマ数',len(A));bk=[i for i in range(len(A)) if L[i]<.6];print('ほぼ黒',[(i,round(i/24,2)) for i in (bk[:1]+bk[-1:])],len(bk));print('止まったコマ(24.5秒まで)',[i for i in range(1,588) if D[i]<.02])
m=np.array([np.median(D[max(1,i-6):i+7]) for i in range(len(D))]);print('急な変化',[(i,round(i/24,2),round(D[i],1),round(m[i],1)) for i in range(1,len(D)) if D[i]>3*m[i]+4]);print('区切りの差',{i:(round(D[i],2),round(m[i],2)) for i in(72,132,192,252,324,420,510,594,600,624)})
v=[depth(i/24) for i in range(600)];print('深度計',v[0],'→',v[-1],'増えるだけ',all(a<=b for a,b in zip(v,v[1:])))
