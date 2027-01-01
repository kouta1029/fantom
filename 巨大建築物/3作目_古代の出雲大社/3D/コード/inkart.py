"""奥行き・面の向きから、墨の線画を作る(2560x1440)。art.npz: 紙の上の線の濃さ"""
import numpy as np,cv2,OpenEXR,json
e=OpenEXR.File('ink.exr'); d={n.split('.',1)[1]:q.pixels for p in e.parts for n,q in p.channels.items()}
Z=np.minimum(d['Depth.Z'],2e4).astype(np.float32); N=np.stack([d['Normal.'+k] for k in 'XYZ'],-1).astype(np.float32); I=np.round([v for k,v in d.items() if 'Material' in k or 'IndexMA' in k][0]); I=I if I.ndim==2 else I[...,0]
H,W=Z.shape; iz=1/Z
def lap(a,s=1): return np.maximum(np.abs(np.roll(a,s,0)+np.roll(a,-s,0)-2*a),np.abs(np.roll(a,s,1)+np.roll(a,-s,1)-2*a))
ed=lap(iz)*Z                                   # 奥行きの折れ目(1/zは平面で直線なので、平面には出ない)
en=np.maximum(np.linalg.norm(N-np.roll(N,1,0),axis=-1),np.linalg.norm(N-np.roll(N,1,1),axis=-1))
b=(I==1).astype(np.float32); 
L=np.maximum(np.clip(ed/.02-.3,0,1),np.clip(en-.35,0,1)*.75)*b
tr=np.clip(ed/.06-.4,0,1)*(1-b)*(Z<1.9e4); far=np.exp(-np.maximum(Z-60,0)/70); tr*=.75*far
sil=np.clip(np.maximum(np.abs(b-np.roll(b,1,0)),np.abs(b-np.roll(b,1,1))),0,1)
sil*=np.where(cv2.dilate(b,np.ones((3,3)))*(Z<cv2.dilate(Z,np.ones((3,3)))-3)*(1-b)>0,.55,1.); ink=np.maximum(np.maximum(L*.85,sil),tr*.5)
for a_ in(ink,sil,L): a_[:3]=0; a_[-3:]=0; a_[:,:3]=0; a_[:,-3:]=0
r=np.random.default_rng(3); n=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),22); n/=n.std(); n2=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),1.3); n2/=n2.std()
q=np.maximum(cv2.GaussianBlur(ink,(0,0),1.0)*1.75,cv2.GaussianBlur(np.maximum(sil,L*.5),(0,0),2.0)*(1.1+.45*n)); q=np.clip(q*(.92+.16*n+.14*n2),0,1)
y=np.linspace(0,1,H,dtype=np.float32)[:,None]; mist=np.where(b>0,1-.8*np.clip((y-.60)/.25,0,1),1-.15*np.clip((y-.75)/.25,0,1))
wash=cv2.GaussianBlur(b*np.clip(.55-.55*N[...,2],0,1),(0,0),3)*(1+.25*n)*.20*(1-np.clip((y-.45)/.25,0,1))   # 薄い墨
np.savez('art.npz',ink=np.clip(q,0,1).astype(np.float32),wash=np.clip(wash,0,1).astype(np.float32),b=b)
pap=np.array([238,233,222],np.float32); im=pap*(1-np.clip(q*.92+wash,0,1)[...,None])+np.array([30,30,34],np.float32)*np.clip(q*.92+wash,0,1)[...,None]
for k,v in json.load(open('ink.json')).items(): cv2.circle(im,(int(v[0]),int(v[1])),8,(255,0,0),2)
cv2.imwrite('o/ink.jpg',im[...,::-1])
