"""1080pの絵を順に描く。 r_go.py 番号  (rq/list.txt: 場面 サンプル コマ,コマ,..)。1まとまりずつ取り合う"""
import sys,os,subprocess,time
w=sys.argv[1];T=f'hd_tmp{w}';os.makedirs(T,exist_ok=True)
S=lambda k:{'c':'shots1','d':'shots2','e':'shots3','g':'shots4','h':'shots4','i':'shots5','j':'shots5'}.get(k[0],'shots')
def jobs():
    for l in open('rq/list.txt'):
        q=l.split()
        if len(q)<3 or q[0][0]=='#': continue
        F=[int(x) for x in q[2].split(',')]
        st=F[1]-F[0] if len(F)>1 else 1;n=12 if len(F)>1 else 1
        for i in range(0,len(F),n):
            g=F[i:i+n]
            if any(b-a!=st for a,b in zip(g,g[1:])): 
                for f in g: yield q[0],q[1],[f],1
            else: yield q[0],q[1],g,st
while 1:
    did=0
    for k,spp,g,st in jobs():
        if all(os.path.exists(f'r1080/{k}_{f:03d}.exr') for f in g): continue
        L=f'rq/{k}_{g[0]:03d}.lock'
        try: os.close(os.open(L,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        t=time.time();r=subprocess.run(['python3',S(k)+'.py',k,'1920','1080',spp,str(g[0]),str(g[-1]+1)],env={**os.environ,'OUT':T,'THR':'2','STEP':str(st),'CODEC':'ZIP'},capture_output=True,text=True);subprocess.run(['python3','karui.py',T,'45'])
        ok=sum(os.path.exists(f'r1080/{k}_{f:03d}.exr') for f in g);print(time.strftime('%H:%M'),k,g[0],g[-1],f'{ok}/{len(g)}',round((time.time()-t)/len(g)),'秒/枚','' if ok==len(g) else (r.stdout+r.stderr)[-300:],flush=True);did=1;break
    if not did: break
print('おわり')
