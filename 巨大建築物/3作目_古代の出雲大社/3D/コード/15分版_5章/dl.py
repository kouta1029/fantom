import edl,sys,os
for l in edl.L:
    if l['id'] in sys.argv[1:]:
        for n in range(l['f0'],l['f0']+l['n']): os.path.exists(f'f/{n:04d}.jpg') and os.remove(f'f/{n:04d}.jpg')
