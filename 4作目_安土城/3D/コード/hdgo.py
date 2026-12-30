"""3Dの絵がそろったカットから1080pで組み立てる。 hdgo.py 番号  出力 fh/chN, fh/f 。終わったカットは rq/ok/ に印"""
import json,os,sys,time,subprocess,importlib,edl
os.makedirs('rq/ok',exist_ok=True);env={**os.environ,'STRICT':'1'};env.pop('LOWR',None)
P={p['id']:(i,p['f0'],p['n']) for i in range(1,8) for p in importlib.import_module(f'ch{i}').P}
for s in edl.S:
    for k,f0,n in s['sh']: P['f:'+k]=('f',f0,n)
FIRE={'2-1','5-15','f:4b'};t00=time.time()
while 1:
    R=json.load(open('rq/deps.json'));SC=json.load(open('rq/scenes.json'));has=set(os.listdir('r1080'));did=0;left=0
    ok=lambda s:all(f'{s}_{f:03d}.exr' in has for f in SC[s])
    for k in sorted(P,key=lambda k:(k[0]!='f',k)):
        m=f'rq/ok/{k}'
        if os.path.exists(m+'.done'): continue
        left+=1
        if k in FIRE and not os.path.exists('o/hd/fire_ch2.mp4'): continue
        if not all(ok(s) for s in R[k] if s[0]!='?'): continue
        try: os.close(os.open(m+'.lock',os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        c,f0,n=P[k];o=f'fh/{"f" if c=="f" else "ch%d"%c}';t=time.time()
        r=subprocess.run(['nice','-n','8','python3','hd.py',*(['comp',k[2:]] if c=='f' else [f'ch{c}',k]),o],env=env,capture_output=True,text=True)
        miss=[f for f in range(f0,f0+n) if not os.path.exists(f'{o}/{f:05d}.jpg')]
        if not miss and r.returncode==0: open(m+'.done','w').write(str(time.time()))
        print(time.strftime('%H:%M'),k,n,'コマ',round(time.time()-t),'秒','' if not miss and r.returncode==0 else f'失敗 {len(miss)} '+r.stderr[-250:],flush=True);did=1;break
    if not left: break
    if not did: time.sleep(20)
print('おわり')
