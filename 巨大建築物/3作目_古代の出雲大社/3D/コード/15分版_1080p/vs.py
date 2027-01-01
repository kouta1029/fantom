"""できた1080pの場面を、確認済みの720p版と全コマ比べる。 vs.py iz5 iz6 …"""
import subprocess as sp,numpy as np,sys,os,importlib.util as U
def rd(p):
    b=sp.run(['ffmpeg','-v','error','-threads','2','-i',p,'-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,180,320).astype(np.int16)
for d in sys.argv[1:]:
    os.chdir('/root/'+d); s=U.spec_from_file_location('e'+d,'edl.py'); m=U.module_from_spec(s); sys.path.insert(0,'.'); s.loader.exec_module(m); sys.path.pop(0)
    T=rd('o/t.mp4')
    for k,l in enumerate(m.L):
        p=f'/root/hd/seg/{d}_{k:02d}.mp4'
        if not os.path.exists(p): continue
        a=rd(p); b=T[l['f0']:l['f0']+l['n']]
        if len(a)!=len(b): print(d,l['id'],'コマ数',len(a),len(b)); continue
        x=np.abs(a-b).mean((1,2)); da=np.abs(np.diff(a,axis=0)).mean((1,2)); db=np.abs(np.diff(b,axis=0)).mean((1,2)); y=np.abs(da-db); w=[int(i) for i in np.where(y>.6+.15*db)[0]]
        print(d,l['id'],'違い 平均%.2f 最大%.2f(%d)'%(x.mean(),x.max(),x.argmax()),'動きの違い 最大%.2f'%y.max(),w[:8] if w else '',flush=True)
