# 使い方: python scripts/render.py 並列数 [カットid…]   できている区間は飛ばす
import sys,os,subprocess,time;sys.path.insert(0,'scripts')
from concurrent.futures import ThreadPoolExecutor
from film import N,ID,BY
import re
NEED={'spool':168,'tester':168,'climbhot':144,'debris':120,'debris2':120,'cubes':150,'cubes2':150,'holder':150,'cnt':192,'bundle':168,'yarn':145,'snap':132,'pillar':300,'cargo':240,'down':150,'ascent':265,'cabin1':132,'cabinb':132,'cabin2':183,'cabin3':168}
ok={k for k,v in NEED.items() if os.path.isdir(q:='seq/'+k.replace('ascent','ascend')) and len(os.listdir(q))>=v}
def need(c):
    s=set()
    for _,n,_,k in c['shots']:
        if n=='cabin':s.add('cabin'+k['v'])
        if n in NEED:s.add(n+('2' if n in('debris','cubes') and k.get('st') else ''))
        if n=='climb' and k.get('v')=='hot':s.add('climbhot')
        if n=='title' and c['id']=='4-1':s.add('spool')
        if n=='cond' and k.get('k',0)==0:s.add('spool')
    return s
CH=200;ids=sys.argv[2:] or ID;J=[];w=[]
for i in ids:
    if need(BY[i])-ok:w.append(i);continue
    J+=[(i,a,min(N[i],a+CH)) for a in range(0,N[i],CH) if not os.path.exists(f'out/{i}_{a:04d}.mp4')]
print('jobs',len(J),'frames',sum(b-a for _,a,b in J),'waiting',w,flush=True);t0=time.time()
def go(j):
    r=subprocess.run([sys.executable,'scripts/film.py',*map(str,j)],capture_output=True,text=True,encoding='utf8',errors='replace');print(j,r.returncode,r.stderr[-300:],round(time.time()-t0),flush=True);return r.returncode
with ThreadPoolExecutor(int(sys.argv[1])) as p:R=list(p.map(go,J))
print('errors',sum(1 for r in R if r))
