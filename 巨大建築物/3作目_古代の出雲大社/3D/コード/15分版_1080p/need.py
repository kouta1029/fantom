"""前からある場面(iz, iz1, iz2)のうち、15分版で使うコマの番号"""
import subprocess,sys,json,os
def need():
    if os.path.exists('/root/hd/need.json'): return json.load(open('/root/hd/need.json'))
    N={'iz':set([704,762,790,800])|set(range(505,527))|set(range(600,682))|set(range(704,763)),'iz1':set([392,744,1118])|set(range(868,962))|set(range(1337,1402)),'iz2':{2140}}
    for d in range(5,13):
        r=json.loads(subprocess.run([sys.executable,'-c',"import sys,json;sys.path.insert(0,'.');import edl;print(json.dumps([(s['d'],s['a'],s['b']) for l in edl.L for s in l['sh'] if s['k']=='J']))"],cwd=f'/root/iz{d}',capture_output=True,text=True).stdout.strip().split('\n')[-1])
        for p,a,b in r: N[p.split('/')[2]]|=set(range(int(min(a,b)),int(max(a,b))+2))
    N={k:sorted(v) for k,v in N.items()}; N['iz']=[x for x in N['iz'] if x<936]; json.dump(N,open('/root/hd/need.json','w')); return N
if __name__=='__main__': print({k:(len(v),v[0],v[-1]) for k,v in need().items()})
