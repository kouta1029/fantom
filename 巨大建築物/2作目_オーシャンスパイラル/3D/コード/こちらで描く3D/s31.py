from g_window import *
W=int(sys.argv[1]) if len(sys.argv)>1 else 640; spp=int(sys.argv[2]) if len(sys.argv)>2 else 24
s=reset(); world('#4FC0E6','#0B62A0','#042C58','#010A1C',st=1.1,rays=.3); lattice(2,2); hall()
person((-7.4,-20.5,0),1.74,0,mat('cloth','#141B20',.8),pose='look')
light('SUN','day',(0,0,50),2.2,'#7FD4F0',math.radians(5),rot=(math.radians(-36),0,math.radians(8)))
light('AREA','fill',(0,-60,30),900,'#2C6E9A',30,target=(0,0,14))
camera((1.5,-45,1.7),(0.5,0,9.0),23,shift=(0,.10)); camjson('s31')
h=W*9//16
rlay('s31_in',W,h,spp,hide=['person','gl'],aux=True)
for o in bpy.context.scene.objects:
    if o.name.startswith('person'): pass
rlay('s31_man',W,h,spp,holdout=['fr','rib','hub','floor','ceil','back','side','post','hand','gr','bench'],hide=['gl'])
