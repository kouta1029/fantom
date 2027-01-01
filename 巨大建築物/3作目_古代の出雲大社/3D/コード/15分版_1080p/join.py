"""台詞ごとの1080pの映像を章ごとにつなぎ、音をつける。最後に全章を1本にする。 join.py [章だけ iz6]"""
import subprocess as sp,sys,os,importlib.util as U
os.chdir('/root/hd'); os.makedirs('out',exist_ok=True); D=['iz5','iz6','iz7','iz8','iz9','iz10','iz11','iz12']; NM=['0_テンポ版']+[f'{i}_第{i}章' for i in range(1,8)]
def edl(d):
    os.chdir('/root/'+d); s=U.spec_from_file_location('e'+d,'edl.py'); m=U.module_from_spec(s); sys.path.insert(0,'.'); s.loader.exec_module(m); sys.path.pop(0); os.chdir('/root/hd'); return m
def nf(p): return int(sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().split(',')[0])
P=[]; W=[]; tot=0; L=[]
for d,n in zip(D,NM):
    e=edl(d); f=0; miss=[]
    for k,l in enumerate(e.L):
        assert l['f0']==f,(d,l['id'],l['f0'],f); f+=l['n']; p=f'seg/{d}_{k:02d}.mp4'
        if not os.path.exists(p): miss.append(l['id']); continue
        c=nf(p); assert c==l['n'],(p,c,l['n']); P.append(p)
    w=float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'/root/{d}/mix.wav'],capture_output=True,text=True).stdout); print(n,f,'コマ',round(f/24,3),'秒 音',round(w,3),'まだ',miss); W.append((f'/root/{d}/mix.wav',f/24)); L.append(tot); tot+=f
print('合計',tot,'コマ',tot/24,'章の頭',L)
if 'go' in sys.argv:
    open('l.txt','w').write(''.join(f"file '{p}'\n" for p in P))
    a=[]; fc=''
    for i,(w,t) in enumerate(W): a+=['-i',w]; fc+=f'[{i}:a]aresample=48000,apad,atrim=0:{t:.6f},asetpts=N/SR/TB[a{i}];'
    fc+=''.join(f'[a{i}]' for i in range(len(W)))+f'concat=n={len(W)}:v=0:a=1[a]'
    sp.run(['ffmpeg','-y','-v','error',*a,'-filter_complex',fc,'-map','[a]','-c:a','pcm_s16le','all.wav'],check=True)
