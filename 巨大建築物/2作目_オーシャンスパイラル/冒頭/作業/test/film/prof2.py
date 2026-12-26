src=open('test/film/prof.py',encoding='utf8').read();i=src.index("S.eevee.motion_blur_steps=1");exec(src[:i])
ob['ガラス'].data.materials[0].use_transparency_overlap=False;go('重なりなし')
ob['ガラス'].data.materials[0].surface_render_method='DITHERED';go('点描のガラス')
