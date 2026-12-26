import sys,subprocess;sys.path.insert(0,'scripts')
from lib import *
import live,chart
from script import C
T=json.load(open('audio/timing.json',encoding='utf8'));ID=[c['id'] for c in C];BY={c['id']:c for c in C}
def fn(n):return getattr(live,n) if hasattr(live,n) and n not in('float','long') and callable(getattr(live,n)) and getattr(live,n).__module__=='live' else getattr(chart,n)
def starts(c):
    s=T[c['id']]['st'];o=[]
    for sh in c['shots']:
        k=sh[0];i=int(k);o.append(0 if k==0 else s[i]+((s[i+1] if i+1<len(s) else T[c['id']]['end'])-s[i])*(k-i)-.12)
    return [round(x*24)/24 for x in o]
N={i:round(T[i]['dur']*24) for i in ID}
def frame(i,f):
    c=BY[i];t=f/24;S=starts(c)+[N[i]/24];j=max(k for k in range(len(c['shots'])) if S[k]<=t+1e-6);k0,name,_,kw=c['shots'][j];st=T[i]['st'];a=S[j];base=int(k0)
    # e(k): ショット先頭の句を0とした句の開始秒
    e=lambda k:(st[base+k]-a) if base+k<len(st) else (T[i]['end']-a+.3*(base+k-len(st)))
    im=fn(name)(t-a,e,S[j+1]-a,**kw)
    if name in('quote','word1','big') or name=='alt' and kw.get('m','two')=='two':im=full(im,1+.028*(t-a)/(S[j+1]-a),.5,.5)   # 文字だけの画はゆっくり寄る
    if i in LAST and i!='8-9':im=fade(im,ss(N[i]/24-.55,N[i]/24-.05,t))
    return im.convert('RGB')
LAST={a for a,b in zip(ID,ID[1:]+['9']) if a[0]!=b[0]}
if __name__=='__main__':
    if sys.argv[1]=='sheet':     # 各ショットの3時点を並べる
        ids=sys.argv[3:];R=[]
        for i in ids:
            S=starts(BY[i])+[N[i]/24]
            for a,b in zip(S,S[1:]):R+=[(i,a+(b-a)*u) for u in(.12,.55,.93)]
        w,h=480,270;cols=6;sh=Image.new('RGB',(w*cols,h*((len(R)+cols-1)//cols)))
        for k,(i,t) in enumerate(R):
            try:m=frame(i,min(N[i]-1,round(t*24))).resize((w,h),Image.LANCZOS)
            except Exception as ex:
                import traceback;tb=traceback.extract_tb(ex.__traceback__)[-1];print(i,round(t,1),type(ex).__name__,ex,tb.filename[-9:],tb.lineno);continue
            ImageDraw.Draw(m).text((4,2),f'{i} {t:.1f}',fill=(255,90,90),font=font(16));sh.paste(m,(w*(k%cols),h*(k//cols)))
        sh.save(sys.argv[2],quality=86);sys.exit()
    i,a,b=sys.argv[1],int(sys.argv[2]),min(N[sys.argv[1]],int(sys.argv[3]))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','2','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','24',f'out/tmp/{i}_{a:04d}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b):p.stdin.write(frame(i,f).tobytes())
    p.stdin.close();r=p.wait();r or os.replace(f'out/tmp/{i}_{a:04d}.mp4',f'out/{i}_{a:04d}.mp4');sys.exit(r)
