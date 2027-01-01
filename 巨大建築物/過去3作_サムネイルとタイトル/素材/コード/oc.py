from base import *
W,sp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; s=start(); world('#1E6A98',.35)
co=bump(mat('co','#55606A',.7),4,8,.2,.01,col_var=.2); rl=mat('rl','#AEB8C0',.25,.9)
box('deck',(3.4,2.6,.18),(2.55,0,-.09),co,bev=.02); box('ledge',(3.4,.16,.10),(2.55,1.22,.05),co,bev=.02)
tube('r',[(.9,1.2,1.05),(4.3,1.2,1.05)],.028,rl,16); tube('r',[(.9,1.2,.6),(4.3,1.2,.6)],.012,rl,10); [tube('r',[(x,1.2,0),(x,1.2,1.05)],.018,rl,10) for x in(.95,1.95,2.95,3.95)]
human((2.02,.35,0),1.72,.25,'man','#3A4650','#1B2026',seed=4); human((2.86,.42,0),1.18,.35,'kid','#C8862C','#2A3440',seed=3)
light('AREA','warm',(-2.5,4.2,1.2),420,'#FFB264',2,target=(2.3,.4,1)); light('AREA','blue',(3.,3.4,5.5),420,'#7CCBFF',2.5,target=(2.3,.4,1.2)); light('AREA','fill',(1.5,-4,3),60,'#8FC4E8',3,target=(2.3,.4,1))
camera((.62,-4.9,1.5),(.62,0,1.42),35); png(out,W,sp,.2)
