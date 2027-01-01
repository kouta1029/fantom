"""字幕(SRT)を、台本の句の開始時刻から作る。1作目と同じ形(1枚に1行、句点で切る)"""
import json,re
D=json.load(open('/home/claude/fig/timeline.json'));OUT='/mnt/project-files/2作目_オーシャンスパイラル/深海都市オーシャンスパイラル_字幕.srt';MX=21
P=[(22.72,23.30,'ここに、'),(23.37,25.45,'街をつなげようとした人たちがいます。'),(28.90,29.85,'深海都市、'),(29.95,31.20,'オーシャンスパイラル。'),(32.67,33.40,'ところが、'),(33.47,34.66,'設計図の街は、'),(34.72,36.60,'海面のすぐ下に浮かんでいます。'),(37.11,37.70,'なぜ、'),(37.77,39.40,'底に沈めないのでしょうか。')]
for c in D['cuts']:
    a=c['at']+[c['end']];sg=[(s[2],s[2]+s[1]-s[0]) for s in c['seg']]
    for k,x in enumerate(c['ph']):
        s,e=a[k],a[k+1]
        for u,v in sg:
            if u-.01<=s<v: e=min(e,v)
        P.append((c['t']+s,c['t']+e,x))
L=[];cur=None
for s,e,x in P:
    if cur and s-cur[1]<.45 and len(cur[2]+x)<=MX and not cur[2].endswith('。'): cur=[cur[0],e,cur[2]+x]
    else:
        if cur: L.append(cur)
        cur=[s,e,x]
L.append(cur)
for k in range(len(L)-1): L[k][1]=min(max(L[k][1]+.22,L[k][0]+.7),L[k+1][0]-.04)
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
open(OUT,'w').write('\n'.join(f'{i+1}\n{f(a)} --> {f(b)}\n{x}\n' for i,(a,b,x) in enumerate(L)))
print(len(L),'枚 最長',max(len(x) for _,_,x in L),[x for _,_,x in L if len(x)>23],'短すぎ',[(x,round(b-a,2)) for a,b,x in L if b-a<.6])
