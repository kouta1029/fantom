"""粒が強いころに書き出した720pだけ、粒を弱める(動いている所はそのまま): grainfix.py id …"""
import subprocess as sp,numpy as np,sys,os
B='/home/claude/bl/'
def lvl(p):
    n=float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout or 0);o=[]
    for k in(.08,.3,.5,.7,.92):
        a=np.frombuffer(sp.run(['ffmpeg','-v','error','-threads','1','-ss',f'{n*k:.3f}','-i',p,'-frames:v','2','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,np.uint8)
        if len(a)<2*921600: continue
        a=a.reshape(-1,720,1280).astype(np.float32);d=(a[1]-a[0])/2**.5;s=d[:704].reshape(44,16,80,16).transpose(0,2,1,3).reshape(-1,256).std(1);m=a[0][:704].reshape(44,16,80,16).mean((1,3)).ravel();q=s[(m>8)&(m<120)]
        if len(q)>60: o.append(float(np.percentile(q,20)))
    return min(o) if o else 0.
for i in sys.argv[1:]:
    p=f'{B}clip720/{i}.mp4';v=lvl(p)
    if v>2.1:
        q=f'{B}clip720/{i}.dn.mp4';f='atadenoise=0a=0.04:0b=0.08:1a=0.04:1b=0.08:2a=0.04:2b=0.08:s=5'
        r=sp.run(['nice','-n','3','ffmpeg','-v','error','-y','-threads','2','-i',p,'-vf',f,'-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-threads','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',q])
        if r.returncode==0: os.replace(p,f'{B}old720/{i}_grain.mp4');os.replace(q,p);print('粒を弱めた',i,round(v,2),'→',round(lvl(p),2),flush=True)
    else: print('粒はそのまま',i,round(v,2),flush=True)
