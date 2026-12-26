import json,sys
sys.path.insert(0,'scripts')
from script import C
T=json.load(open('audio/timing.json',encoding='utf8'));S=json.load(open('audio/starts.json'))['start']
f=lambda t:(lambda m:'%02d:%02d:%02d,%03d'%(m//3600000,m//60000%60,m//1000%60,m%1000))(round(t*1000))
R=[]
for c in C:
    if not c['n']:continue
    i=c['id'];cl=T[i]['cl'];st=T[i]['st']+[T[i]['end']];g=[];cur=[0]
    for k in range(1,len(cl)):
        n=sum(len(cl[j]) for j in cur)
        if (cl[k-1].endswith('。') and n>5) or n+len(cl[k])>27:g.append(cur);cur=[k]
        else:cur.append(k)
    g.append(cur)
    for a in g:R.append([S[i]+st[a[0]],S[i]+st[a[-1]+1]-(.06 if a[-1]+1<len(cl) else -.35),''.join(cl[j] for j in a),i])
for a,b in zip(R,R[1:]):a[1]=min(a[1],b[0]-.04)
open('../投稿用/宇宙エレベーター_全編_字幕.srt','w',encoding='utf-8').write('\n'.join(f'{k+1}\n{f(a)} --> {f(b)}\n{s}\n' for k,(a,b,s,_) in enumerate(R)))
print(len(R),'最短',min((round(b-a,2),s) for a,b,s,_ in R),'最長字数',max(len(s) for *_,s,_ in R),'最速 字/秒',max((round(len(s)/(b-a),1),s) for a,b,s,_ in R))
