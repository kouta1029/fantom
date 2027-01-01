"""第6章の終わりの二人の影。向き合う横向きの形を、透明の背景で描く"""
from shots5 import *
import shots
for nm,rot in(('l',-1.05),('r',1.05)):
    s=reset();M.clear();BX.clear();mats();random.seed(1);shots.samurai((0,0,0),rot,1.7,res=.007,wings=True,top=(.01,.01,.01),bot=(.01,.01,.01),seed=3);flush();world((1,1,1),(1,1,1),1.);camera((0,-3.0,1.32),(0,0,1.32),50)
    s.render.film_transparent=True;s.render.resolution_x=720;s.render.resolution_y=720;s.cycles.samples=16;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=f'/home/claude/w/o/kage_{nm}.png';bpy.ops.render.render(write_still=True)
