"""描いた絵から、使わない「ざらつき取り前の絵」を外して小さくする"""
import OpenEXR,numpy as np,glob,os,time,sys
for f in sorted(glob.glob('/root/hd/iz[12]/k/*.exr')+glob.glob('/root/hd/iz/k/*.exr')):
    if 'tmp' in f or os.path.getsize(f)<17e6 or time.time()-os.path.getmtime(f)<30: continue
    d={n:q.pixels for p in OpenEXR.File(f).parts for n,q in p.channels.items()}
    if not any('Noisy' in k for k in d): continue
    c=np.clip(d['ViewLayer.Combined'],0,65000).astype(np.float16); z=d['ViewLayer.Depth.Z'].astype(np.float32); t=f+'.pk'
    OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'ViewLayer.Combined':c,'ViewLayer.Depth.Z':z}).write(t)
    e={n:q.pixels for p in OpenEXR.File(t).parts for n,q in p.channels.items()}
    assert (e['ViewLayer.Depth.Z']==z).all() and e['ViewLayer.Combined'].shape==c.shape and (e['ViewLayer.Combined']==c).all(),f
    os.replace(t,f)
    if len(sys.argv)>1: break
