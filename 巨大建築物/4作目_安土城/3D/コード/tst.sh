# tst.sh 章 番号,.. 位置,..  -> o/T.png に並べる
cd /home/claude/w; rm -rf f_t; for k in ${2//,/ }; do python3 $1.py $k f_t $3 & done; wait
python3 - <<'P'
import glob,cv2,numpy as np
I=[cv2.resize(cv2.imread(p),(640,360)) for p in sorted(glob.glob('f_t/*.jpg'))]
while len(I)%3: I.append(I[0]*0)
cv2.imwrite('o/T.png',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]))
P
