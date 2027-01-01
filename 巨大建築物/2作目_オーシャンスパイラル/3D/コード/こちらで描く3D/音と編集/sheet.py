"""できた動画を確かめる: sheet.py 出力 列数 1本あたりの枚数 動画…  (真っ黒なコマ、同じコマの続きも数える)"""
import sys,subprocess as sp,numpy as np
from PIL import Image,ImageDraw
out,cols,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);W,H=480,270;T=[]
for p in sys.argv[4:]:
    a=np.frombuffer(sp.run(['ffmpeg','-v','error','-threads','2','-i',p,'-vf',f'scale={W}:{H}:flags=fast_bilinear','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
    m=a[:,::4,::4].reshape(len(a),-1).mean(1);d=np.abs(a[1:,::4,::4].astype(np.int16)-a[:-1,::4,::4]).reshape(len(a)-1,-1).mean(1);j=np.abs(np.diff(m))
    print(p.split('/')[-1],len(a),'コマ 明るさ',round(m.min(),1),'-',round(m.max(),1),'真っ黒',int((m<1).sum()),'止まったコマ',int((d<.02).sum()),'急な明るさの変化',[int(i+1) for i in np.argsort(-j)[:3] if j[i]>max(4,.18*m.mean())],'動きの平均',round(float(d.mean()),2),'最大',round(float(d.max()),1),'@',int(d.argmax()+1))
    for f in np.linspace(0,len(a)-1,k).round().astype(int): im=Image.fromarray(a[f]);ImageDraw.Draw(im).text((6,4),f"{p.split('/')[-1][:-4]} {f/24:.2f}",fill=(255,230,120));T.append(im)
R=-(-len(T)//cols);S=Image.new('RGB',(W*cols,H*R))
for i,im in enumerate(T): S.paste(im,(i%cols*W,i//cols*H))
S.save(out,quality=88)
