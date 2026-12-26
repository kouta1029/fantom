"""トンネルのカット(4-3a)を、このパソコンのCPUで描く(GPUが使えないとき用)。
  blender.exe -b tun1920.blend -t 6 -P tonneru_cpu.py -- 8 0 138 1       サンプル数 最初のコマ 最後のコマ 進む向き(1 か -1)
2つ同時に動かしてよい(同じコマは描かない)。できた絵は kekka フォルダ。stop.txt を置くと、いまのコマで止まる。"""
import bpy, os, sys, time
spp, f0, f1, st = [int(x) for x in sys.argv[sys.argv.index('--') + 1:][:4]]
R = os.path.dirname(os.path.abspath(__file__)) + os.sep; O = R + 'kekka' + os.sep; os.makedirs(O, exist_ok=True)
s = bpy.context.scene; s.cycles.device = 'CPU'; s.cycles.samples = spp
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.use_persistent_data = True
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 900, 100
im = s.render.image_settings; im.media_type = 'IMAGE'; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; im.exr_codec = 'DWAA'
print('Blender', bpy.app.version_string, 'CPU', s.render.threads, 'スレッド', spp, 'サンプル', flush=True)
for f in range(f0, f1 + st, st):
    if os.path.exists(R + 'stop.txt'): print('stop.txt があるので止めます', flush=True); break
    p = f'{O}{f:04d}'
    if os.path.exists(p + '.exr'): continue
    try: os.close(os.open(p + '.lock', os.O_CREAT | os.O_EXCL))
    except FileExistsError: continue
    t0 = time.time(); s.frame_set(f); s.render.filepath = p + '_.exr'
    bpy.ops.render.render(write_still=True); os.replace(p + '_.exr', p + '.exr')
    print('FRAME', f, round(time.time() - t0, 1), 's', os.path.getsize(p + '.exr') // 1000, 'KB', flush=True)
n = len([x for x in os.listdir(O) if len(x) == 8 and x.endswith('.exr')]); print('できたコマ', n, '/ 139', flush=True)
