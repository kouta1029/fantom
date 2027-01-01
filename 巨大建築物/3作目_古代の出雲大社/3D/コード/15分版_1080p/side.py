import subprocess as sp,cv2,numpy as np,sys,os,importlib.util as U
R=[]
def g(f,m): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-vf',f"select='eq(n,{m})',scale=960:540",'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout,np.uint8).reshape(540,960,3)
for a in sys.argv[2:]:
    d,i,q=a.split(':'); os.chdir('/root/'+d); s=U.spec_from_file_location('e'+d,'edl.py'); m=U.module_from_spec(s); sys.path.insert(0,'.'); s.loader.exec_module(m); sys.path.pop(0)
    k,l=[(k,l) for k,l in enumerate(m.L) if l['id']==i][0]; R.append(cv2.resize(np.hstack([g(f'/root/hd/seg/{d}_{k:02d}.mp4',int(q)),g('o/t.mp4',l['f0']+int(q))]),(1240,349)))
cv2.imwrite(sys.argv[1],np.vstack(R))
