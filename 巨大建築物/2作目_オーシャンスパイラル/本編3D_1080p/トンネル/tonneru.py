"""トンネルのカット(4-3a)を、このパソコンの Blender で描く。
  blender.exe -b tun1920.blend -P tonneru.py -- test 60 32      1コマだけ描いて、時間を見る(コマ番号、サンプル数)
  blender.exe -b tun1920.blend -P tonneru.py -- all 32          0〜138コマ目を描く(できているコマは飛ばす)
できた絵は kekka フォルダに入る。stop.txt を置くと、いまのコマで止まる。"""
import bpy, os, sys, time
a = sys.argv[sys.argv.index('--') + 1:]
R = os.path.dirname(os.path.abspath(__file__)) + os.sep
s = bpy.context.scene
P = bpy.context.preferences.addons['cycles'].preferences
gpu = None
for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try:
        P.compute_device_type = t; P.get_devices()
    except Exception as e:
        continue
    d = [x for x in P.devices if x.type == t]
    if d:
        for x in P.devices: x.use = x.type == t
        gpu = t; print('GPU', t, [x.name for x in d], flush=True); break
print('Blender', bpy.app.version_string, 'GPU', gpu, flush=True)
if gpu is None:
    print('GPUが見つからないので、描かずに終わります', flush=True); sys.exit(3)
s.cycles.device = 'GPU'
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
try: s.cycles.denoising_use_gpu = True
except Exception: pass
s.render.use_persistent_data = True
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100
im = s.render.image_settings
try: im.media_type = 'IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; im.exr_codec = 'DWAA'
O = R + 'kekka' + os.sep; os.makedirs(O, exist_ok=True)
if a[0] == 'test': F, spp = [int(a[1])], int(a[2])
else: F, spp = list(range(0, 139)), int(a[1])
s.cycles.samples = spp
for f in F:
    if os.path.exists(R + 'stop.txt'): print('stop.txt があるので止めます', flush=True); break
    p = f'{O}{f:04d}' if a[0] != 'test' else f'{O}test_{f:04d}_{spp}'
    if a[0] != 'test' and os.path.exists(p + '.exr'): continue
    t0 = time.time(); s.frame_set(f); s.render.filepath = p + '_.exr'
    bpy.ops.render.render(write_still=True); os.replace(p + '_.exr', p + '.exr')
    print('FRAME', f, round(time.time() - t0, 1), 's', os.path.getsize(p + '.exr') // 1000, 'KB', flush=True)
n = len([x for x in os.listdir(O) if len(x) == 8 and x.endswith('.exr')])
print('できたコマ', n, '/ 139', flush=True)
if a[0] == 'all' and n == 139:
    import zipfile
    with zipfile.ZipFile(R + 'tun1920_.zip', 'w', zipfile.ZIP_STORED) as z:
        for f in F: z.write(f'{O}{f:04d}.exr', f'{f:04d}.exr')
    os.replace(R + 'tun1920_.zip', R + 'tun1920.zip'); print('まとめ', os.path.getsize(R + 'tun1920.zip') // 1000000, 'MB', flush=True)
