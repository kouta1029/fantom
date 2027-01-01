from shots import *
import sys
setup(1280,720,int(sys.argv[1])); c.use_denoising='nd' not in sys.argv
for t in map(float,sys.argv[2].split(',')): render(t,'o/p%05.2f.exr'%t)
if 'st' in sys.argv:
    S.render.image_settings.color_depth='16'
