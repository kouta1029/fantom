"""1080pのコマを通し番号で並べる。 fh/f と fh/chN -> fah/ 。足りないコマを知らせる"""
import os,shutil,importlib
shutil.rmtree('fah',ignore_errors=True);os.mkdir('fah');o=0;bad=0
for d,n in [('f',1158)]+[(f'ch{c}',importlib.import_module(f'ch{c}').END) for c in range(1,8)]:
    miss=0
    for i in range(n):
        p=os.path.abspath(f'fh/{d}/{i:05d}.jpg')
        if os.path.exists(p): os.symlink(p,f'fah/{o+i:06d}.jpg')
        else: miss+=1
    if miss: print(d,'足りない',miss)
    bad+=miss;o+=n
print('コマ',o,'足りない',bad)
