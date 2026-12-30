"""描いた1080pの絵を軽くして r1080/ へ移す。 karui.py 入力フォルダ 圧縮の強さ"""
import sys,os,glob,time,numpy as np,OpenEXR
d,lv=sys.argv[1],float(sys.argv[2]);O=sys.argv[3] if len(sys.argv)>3 else 'r1080'
for p in sorted(glob.glob(d+'/*.exr')):
    try: ch={k:c.pixels for q in OpenEXR.File(p).parts for k,c in q.channels.items()}
    except Exception: continue
    a=next(v for k,v in ch.items() if k.endswith('Combined'))[...,:3].astype(np.float16);z=np.clip(next(v for k,v in ch.items() if 'Depth' in k),0,6e4).astype(np.float16);b=os.path.basename(p)
    OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage,'dwaCompressionLevel':lv},{'RGB':a,'Z':z}).write(f'{O}/.{b}');os.rename(f'{O}/.{b}',f'{O}/{b}');os.remove(p)
