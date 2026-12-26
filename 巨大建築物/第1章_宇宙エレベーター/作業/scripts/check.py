import sys,os,subprocess
sys.path.insert(0,'作業/scripts');import cuts
from concurrent.futures import ThreadPoolExecutor as E
J=[(k,a,min(a+120,n)-a) for k,n in cuts.N.items() for a in range(0,n,120)]
def f(j):
    k,a,w=j;r=subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'作業/out/{k}_{a:04d}.mp4'],capture_output=True,text=True).stdout.strip()
    return None if r==str(w) else f'{k} {a} {a+120}'
bad=[x for x in E(4).map(f,J) if x]
if bad:print('\n'.join(bad))
