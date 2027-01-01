"""カメラだけが動くカットの視点を書き出す -> cams.npz (comp.Seq が間のコマを正しく作るのに使う)"""
from shots5 import *
import shots1,shots4
from mathutils import Vector
R={}
for k in('c02','c06','d07b','e07','e08','g06','g08','g10','h13','j15'):
    L=[]
    for f in range(0,420):
        l,g,le=(shots4.CAMS[k](f/24) if k=='g10' else shots1.cam1(k,f));q=(Vector(g)-Vector(l)).to_track_quat('-Z','Y').to_matrix();L.append([*l,*[q[i][j] for i in range(3) for j in range(3)],le])
    R[k]=np.array(L)
np.savez('cams.npz',**R)
