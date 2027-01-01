"""声の差し替え: 作り直した行を音声フォルダに入れ、字幕と時間割の開始時刻を新しい声に合わせる(カットの長さは変えない)
fixvo.py 作り直した声のフォルダ"""
import json,shutil,os,sys
P='/mnt/project-files/2作目_オーシャンスパイラル/'; F='/home/claude/fig/timeline.json'; H=sys.argv[1].rstrip('/')+'/'; J={'4-6':json.load(open(H+'4-6.json')),**json.load(open(H+'直し結果.json'))}
o=P+'音声/差し替え前/'; os.makedirs(o,exist_ok=True); D=json.load(open(F)); C={c['id']:c for c in D['cuts']}; Q=json.load(open(P+'音声/区切り.json')); N=json.load(open(P+'音声/長さ.json')); mx=0
for k,x in J.items():
    c=C[k]; a=c['seg'][0][2]; assert len(c['seg'])==1 and len(x['starts'])==len(c['ph']),k
    if not os.path.exists(o+k+'.wav'): shutil.copyfile(P+'音声/'+k+'.wav',o+k+'.wav')
    shutil.copyfile(H+k+'.wav',P+'音声/'+k+'.wav'); at=[round(a+s,3) for s in x['starts']]; dv=max(abs(p-q) for p,q in zip(at,c['at'])); mx=max(mx,dv)
    print(k,'長さ',N[k],'から',x['length'],'句のずれ最大',round(dv,2),'余り',round(c['d']-a-x['length'],2)); Q[k]=x['starts']; N[k]=x['length']; c['at']=at; c['seg']=[[0,x['length'],a]]; c['end']=round(a+x['length'],3)
C['4-6']['ph'][0]='燃料は要りません。'
for p in (P+'音声/原稿.txt',P+'タイムライン_オーシャンスパイラル.md'):
    s=open(p).read(); print(p.split('/')[-1],s.count('燃料はいりません'),'か所'); open(p,'w').write(s.replace('燃料はいりません','燃料は要りません'))
json.dump(Q,open(P+'音声/区切り.json','w'),ensure_ascii=False,indent=0); json.dump(N,open(P+'音声/長さ.json','w'),ensure_ascii=False,indent=0); json.dump(D,open(F,'w'),ensure_ascii=False,indent=0); print('ずれ最大',round(mx,2))
