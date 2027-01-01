"""仮編集の部品から、全ショットの見取り図を作る: board.py 出力の頭 → 頭_1.jpg … (1枚35ショット)"""
import json,sys,subprocess as sp,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import numpy as np
S='/home/claude/snd/seg/';SH=json.load(open('/home/claude/fig/timeline.json'))['shots'];W,H=384,216
def g(s):
    p=S+s['id']+'.mp4'
    if not os.path.exists(p): return Image.new('RGB',(W,H),(40,10,10))
    a=sp.run(['ffmpeg','-v','error','-threads','1','-ss',f"{s['d']*.6:.2f}",'-i',p,'-frames:v','1','-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return Image.frombytes('RGB',(W,H),a) if len(a)==W*H*3 else Image.new('RGB',(W,H),(60,0,60))
with ThreadPoolExecutor(3) as ex: I=list(ex.map(g,SH))
for k in range(0,len(I),35):
    o=Image.new('RGB',(W*5,H*7));d=ImageDraw.Draw(o)
    for j,im in enumerate(I[k:k+35]): x,y=j%5*W,j//5*H;o.paste(im,(x,y));d.rectangle((x,y,x+46,y+13),fill=(0,0,0));d.text((x+3,y+1),SH[k+j]['id'],fill=(255,225,110))
    o.save(f'{sys.argv[1]}_{k//35+1}.jpg',quality=88)
print(len(I))
