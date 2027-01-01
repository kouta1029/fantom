# tst2.sh 章 番号,.. 位置,.. 出力  試し描き(r_t)で合成を確かめる
cd /home/claude/w; O=f_t_$4; rm -rf $O; export RD=${5:-r_t/}; for k in ${2//,/ }; do python3 $1.py $k $O $3; done; python3 - $O $4 <<'P'
import glob,cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(p),(480,270)) for p in sorted(glob.glob(sys.argv[1]+'/*.jpg'))]
while len(I)%4: I.append(I[0]*0)
cv2.imwrite(f'o/{sys.argv[2]}.png',np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
P
