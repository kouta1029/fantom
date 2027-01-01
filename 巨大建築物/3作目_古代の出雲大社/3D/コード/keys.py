"""4コマごとに描く。途中で止めても続きから始められる。 keys.py 秒数の上限"""
import sys,os,json,time
T0=time.time(); LIM=float(sys.argv[1]); from shots import *
CUTS=[(0,144),(144,360),(360,528),(528,698)]; FPS=24
def keys():
    r=[]
    for a,b in CUTS: r+=sorted(set(list(range(a,b,4))+[b-1]))
    return r
if __name__=='__main__':
    setup(1280,720,4); c.adaptive_threshold=0; S.view_layers[0].use_pass_z=True
    try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'
    os.makedirs('k',exist_ok=True); cam=json.load(open('k/cam.json')) if os.path.exists('k/cam.json') else {}
    K=keys(); K=[k for i in range(8) for k in K[i::8]] if len(sys.argv)>2 else K
    for f in K:
        p=f'k/{f:04d}.exr'
        if os.path.exists(p) and str(f) in cam: continue
        if time.time()-T0>LIM: break
        render(f/FPS,p)
        cam[f]=1; json.dump(cam,open('k/cam.json','w'))
    # 全コマのカメラ
    A={}
    for f in range(698): shot(f/FPS); A[f]=[[list(r) for r in co.matrix_basis],cd.lens]
    json.dump(A,open('k/all.json','w')); print('残り',sum(not os.path.exists(f'k/{f:04d}.exr') for f in keys()))
