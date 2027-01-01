import sys,os; import comp10 as C; cv2=C.cv2
i,m=int(sys.argv[1]),int(sys.argv[2]); ids=sys.argv[3:]
F=[l['f0']+q for l in C.LN if not ids or l['id'] in ids for q in range(l['n'])]
for n in F[i::m]:
    p=f'f/{n:04d}.jpg'
    if not os.path.exists(p): cv2.imwrite(p,C.frame(n)[...,::-1],[1,96])
