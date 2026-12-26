import os,sys,time
os.environ['FL']='212';src=open('scripts_film/shot.py',encoding='utf8').read();sys.path.insert(0,'scripts_film');__file__=os.path.abspath('scripts_film/shot.py');exec(compile(src,'shot','exec'))
def go(n):
    S.render.filepath=HERE+'/test/film/prof/x.jpg';a=time.time();bpy.ops.render.render(write_still=True);print('TIME',n,round(time.time()-a,2),flush=True)
go('そのまま')
S.eevee.motion_blur_steps=1;go('ぶれ1段')
S.render.use_motion_blur=False;go('ぶれなし')
def hid(n):
    for o in bpy.data.collections[n].objects:o.hide_render=True
hid('魚');go('魚なし');hid('展望室');go('展望室なし')
sea.hide_render=True;go('海面なし')
ob['ガラス'].hide_render=True;go('ガラスなし')
for n in('海藻','骨組みの部品'):ob[n].hide_render=True
go('部品なし')
for o in ob:
    if o.type=='LIGHT':o.hide_render=True
go('灯りなし')
