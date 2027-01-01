"""1080pのコマを書き、台詞ごとの短い映像にする。材料の絵がまだの所は飛ばして、あとで戻る。 hdgo.py izN i m [1回だけ]"""
import sys,os,time,subprocess,glob; sys.path.insert(0,'/root/hd'); os.environ['NOLOW']='1'; os.environ['OPENCV_LOG_LEVEL']='OFF'
import numpy as np,cv2 as C,shim; from fixes import FIX
d=sys.argv[1]; i,m=int(sys.argv[2]),int(sys.argv[3]); OLD=d in('iz','iz1','iz2'); M=shim.load_old(d) if OLD else shim.load(d,FIX); C.setNumThreads(1)
import re
if OLD:
    from need import need
    os.makedirs(f'/root/hd/{d}/f',exist_ok=True); X=need()[d]; X=[x for k in range(0,len(X),12) if (k//12)%m==i for x in X[k:k+12]]; bad=0
    for n in X:
        p=f'/root/hd/{d}/f/{n:04d}.jpg'
        if os.path.exists(p): continue
        try: C.imwrite(p+'.t.jpg',M.frame(n)[...,::-1],[1,95]); os.rename(p+'.t.jpg',p)
        except (FileNotFoundError,RuntimeError) as e: bad+=1
    print(d,'残り',bad); sys.exit()
import edl
LS=[l for l in edl.L]; done=0; miss=[]
for k,l in enumerate(LS):
    if k%m!=i: continue
    out=f'/root/hd/seg/{d}_{k:02d}.mp4'
    if os.path.exists(out): continue
    pr=None; t=time.time()
    try:
        for n in [l['f0']+l['n']-1,l['f0']+l['n']//2]+[l['f0']+s['f0'] for s in l['sh']]+[l['f0']+s['f1']-1 for s in l['sh']]: M.frame(n)      # 材料がそろっているかを先に見る
        pr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-preset','veryfast','-crf','13','-threads','2',out+'.t.mp4'],stdin=subprocess.PIPE)
        for q in range(l['n']): pr.stdin.write(np.ascontiguousarray(M.frame(l['f0']+q)).tobytes())
        pr.stdin.close(); assert pr.wait()==0; os.rename(out+'.t.mp4',out); print(d,k,l['id'],l['n'],round(time.time()-t),'秒',flush=True)
    except (FileNotFoundError,RuntimeError) as e:
        if pr: pr.stdin.close(); pr.wait(); os.path.exists(out+'.t.mp4') and os.remove(out+'.t.mp4')
        miss.append(l['id'])
print(d,'まだ',miss,flush=True)
