"""全編のコマを並べる: python3 join.py 1,2,..  -> fa/ に通し番号のリンク。足りないコマを知らせる"""
import sys,os,glob,shutil,importlib
C=[int(x) for x in sys.argv[1].split(',')];shutil.rmtree('fa',ignore_errors=True);os.mkdir('fa');o=0
for d,n in [('f',1158)]+[(f'f{c}',importlib.import_module(f'ch{c}').END) for c in C]:
    miss=[i for i in range(n) if not os.path.exists(f'{d}/{i:05d}.jpg')]
    for i in range(n):
        if i not in set(miss[:0]) and os.path.exists(f'{d}/{i:05d}.jpg'): os.symlink(os.path.abspath(f'{d}/{i:05d}.jpg'),f'fa/{o+i:06d}.jpg')
    if miss: P=importlib.import_module('ch'+d[1:]).P;print(d,'足りない',len(miss),[p['id'] for p in P if any(p['f0']<=i<p['f0']+p['n'] for i in miss)])
    o+=n
print('コマ',o,'秒',o/24)
