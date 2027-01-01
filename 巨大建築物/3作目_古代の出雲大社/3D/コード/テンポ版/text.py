import glob,re,os,functools,io
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D='/root/fnt/x/package/files/'
@functools.lru_cache(None)
def cmap(w):
    m={}
    for p in sorted(glob.glob(f'{D}shippori-mincho-*-{w}-normal*.woff2')):
        for c in TTFont(p,lazy=True).getBestCmap(): m.setdefault(c,p)
    return m
@functools.lru_cache(None)
def font(p,s):
    q='/root/iz/fnt/'+os.path.basename(p)[:-5]+'ttf'
    if not os.path.exists(q): f=TTFont(p); f.flavor=None; f.save(q)
    return ImageFont.truetype(q,s)
def line(tx,size,w=600,sp=.0):
    """1行の文字を、白地なしの濃さ(0〜1)で返す"""
    x=size*.2; im=Image.new('L',(int(size*(len(tx)*(1+sp)+1)),int(size*1.7)),0); d=ImageDraw.Draw(im)
    for ch in tx:
        f=font(cmap(w)[ord(ch)],size); d.text((x,size*1.25),ch,255,font=f,anchor='ls'); x+=f.getlength(ch)+size*sp
    return np.asarray(im)[:,:int(x+size*.2)].astype(np.float32)/255
