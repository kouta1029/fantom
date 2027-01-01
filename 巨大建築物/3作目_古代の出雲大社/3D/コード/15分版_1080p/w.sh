python3 ~/hd/pack.py; sleep ${1:-275}; bash ~/hd/clean.sh >/dev/null 2>&1; bash ~/hd/st.sh 2>/dev/null | grep -v FileNot; awk '$2!=0' ~/hd/q.log | tail -5
python3 - <<'P'
import json,os
r=0
for d in('iz2',):
    N=json.load(open(f'/root/hd/nk_{d}.json')); q=sum(not os.path.exists(f'/root/hd/{d}/k/{k:04d}.exr') for k in N); r+=q; print(d,'残り',q,'/',len(N),end='  ')
print('計',r,'iz3B',len([f for f in os.listdir('/root/hd/iz3/k') if f[0]=='B']),'/55')
P
