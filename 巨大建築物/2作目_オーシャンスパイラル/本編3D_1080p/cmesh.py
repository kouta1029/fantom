from ras import *
from water import *
from c_gond import lookcam
"""焼き付けた街を、自分の描画用の形にまとめる"""
CZ=-262.; WARM=np.array([1.,.56,.24],np.float32)
_C={}
def city(detail=1,raw=B+'lay/city_raw.npz'):
    """detail=1: 骨組みの部品と海藻まで。0: 遠くから見る用"""
    if detail in _C: return _C[detail]
    d=np.load(raw); V,T=d['V'].astype(np.float64),d['T']; M=Mesh(); N=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; Vt=V[T]
    # 焼き付けのざらつきを、同じ面の隣どうしでならす
    d=dict(d); ck,sk=d['city'].copy(),d['sky'].copy(); Nk=np.round(np.repeat(N,3,0)*2).astype(np.int64)
    for n_,it in(('床と橋',5),('塔',2),('街',1),('外の骨組み',2)):
        a_=slice(*(d['r:'+n_].cumsum())); m_=slice(a_.start*3,a_.stop*3); key=np.concatenate([np.round(V[T[a_]].reshape(-1,3)*10).astype(np.int64),Nk[m_]],1); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); cn=np.bincount(iv).astype(np.float64)
        for X_ in(ck,sk):
            x_=X_[a_]
            for _ in range(it): m3=np.repeat(x_.mean(1,keepdims=True),3,1).reshape(-1,3)*.6+x_.reshape(-1,3)*.4; x_=np.stack([np.bincount(iv,m3[:,k])/cn for k in range(3)],-1)[iv].reshape(-1,3,3).astype(np.float32)
            X_[a_]=x_
    d['city'],d['sky']=ck,sk
    def add(n,al,f=0,em=None,uv=None,p4=(3,3,.5,1),g=0,c1=1.,c0=1.,sel=None):
        s,c=d['r:'+n]; k=np.arange(s,s+c); k=k if sel is None else k[sel]; al=np.asarray(al,np.float32); t=T[k]; u,iv=np.unique(t,return_inverse=True); C1=al*d['city'][k]*c1; C1=C1 if em is None else C1+np.asarray(em,np.float32); M.add(V[u],iv.reshape(-1,3),f,al*d['sky'][k]*c0,C1,uv=uv,p4=p4,g=g,a=al)
    add('外の骨組み',(.42,.46,.47),32,c1=.55); add('受け口',(.42,.46,.47),32); add('細い桟',(.34,.37,.38),c1=.55); k_=slice(*(d['r:床と橋'].cumsum())); vi,iv_=np.unique(T[k_],return_inverse=True); q=np.array([fbm(a*.045,b*.045+c*.1,5,3) for a,b,c in V[vi]]); q=np.clip((q-.50)/.2,0,1)[iv_.reshape(-1,3)]*np.where(N[k_,2]>-.3,1.,.12)[:,None]; add('床と橋',(.20,.21,.21),em=np.array([1.,.62,.30],np.float32)*(q*.10+.006)[...,None],c1=.42); add('木々',(.082,.150,.052),128,em=np.array([.07,.13,.04],np.float32)*.014,c1=.36)
    for n,cw,ch,on,gn,al in(('街',2.3,3.4,.50,1.45,(.30,.31,.32)),('塔',2.6,5.6,.64,1.7,(.36,.38,.40))):
        s,c=d['r:'+n]; k=np.arange(s,s+c); w=np.abs(N[k,2])<.5; rn=d['a:'+n]; q=Vt[k]; u=q[...,0]*-N[k,1][:,None]+q[...,1]*N[k,0][:,None]; uv=np.stack([u,q[...,2]],-1); cen=q.mean(1)
        if n=='塔': rn=(np.round(np.degrees(np.arctan2(cen[:,1],cen[:,0]))/40)%9)/9.
        bl=np.array([fbm(a*.021,b*.021+c_*.03,7,3) for a,b,c_ in cen]); bl=np.clip((bl-.34)/.28,0,1)*.80+.20; G_=1+(rn*997).astype(int)%600
        add(n,al,2,em=WARM*(bl*.030+.004)[w][:,None,None],uv=uv[w],p4=np.stack([np.full(w.sum(),cw),np.full(w.sum(),ch),np.full(w.sum(),on),gn*bl[w]],1),g=G_[w],sel=np.nonzero(w)[0],c1=.22); add(n,al,0,sel=np.nonzero(~w)[0],c1=.34)
    add('街灯',(0,0,0),5,em=np.array([1.,.74,.42])*5,g=0); add('縁の灯',(0,0,0),5,em=np.array([.62,.88,1.])*2.6,g=0)
    if detail:
        from scipy.spatial import cKDTree
        s,c=d['r:外の骨組み']; k=np.arange(s,s+c); tr=cKDTree(Vt[k].mean(1)); 
        for n,al,f in(('骨組みの部品',(.40,.43,.44),32),('海藻',(.060,.075,.030),0)):
            v,t=d['V:'+n].astype(np.float64),d['T:'+n]; cen=v[t].mean(1); nn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; _,i=tr.query(cen,k=12); w=np.maximum((N[k][i]*nn[:,None]).sum(-1),0)**2+.02; w/=w.sum(1,keepdims=True); a0=(d['sky'][k].mean(1)[i]*w[...,None]).sum(1);a1=(d['city'][k].mean(1)[i]*w[...,None]).sum(1); al=np.asarray(al,np.float32); M.add(v,t,f,np.repeat((al*a0)[:,None],3,1).astype(np.float32),np.repeat((al*a1)[:,None],3,1).astype(np.float32),a=al)
    _C[detail]=M.done(); return _C[detail]
def glass(raw=B+'lay/city_raw.npz'):
    if 'g' in _C: return _C['g']
    d=np.load(raw); M=Mesh(); v,t=d['V:ガラス'].astype(np.float64),d['T:ガラス']; c=v[t].mean(1)-np.array([0,0,CZ]); n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); t=np.where(((n*c).sum(1)>0)[:,None],t,t[:,::-1]); r=np.repeat(d['a:ガラス'][:,None,None],3,1)*np.ones((1,1,3),np.float32); M.add(v,t,64,r,0*r); _C['g']=M.done(); return _C['g']
def shell(im,cam,g0=(1,1,1),k=1.,sig=(0,0,0),n=4,crop=1.,sph=(0,0,CZ,250.),wat=None):
    """透明なパネルの反射を、手前と奥の両方に重ねる"""
    G=glass(); a,_=draw(G,cam,n,crop=crop,g0=g0,sig=sig,sph=sph,near=1.); b,_=draw(G,cam,n,crop=crop,g0=g0,sig=sig,sph=sph,near=1.,back=True); return im*(1-a[...,3:4]*.05)+(a[...,:3]*np.clip(1-0*a[...,3:4],0,1)+b[...,:3]*.8)*k
def sea(cam,t,**k):
    """水の背景。光の筋は、カメラの向きに合わせて上から降ろす"""
    a=math.atan2(-cam.R[0,2],-cam.R[1,2]); return water(cam,t,sun=(a+k.pop('da',.05),k.pop('sz',1.9)),**k)
def move(M,d):
    o=Mesh(); [setattr(o,k,getattr(M,k)) for k in('T','F','C0','C1','U','P4','G','N','A')]; o.V=M.V+np.asarray(d,float); return o
if __name__=='__main__':
    import importlib.util; sp_=importlib.util.spec_from_file_location('pth','/home/claude/pc/scripts_film/path.py'); P=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(P); from PIL import Image
    t0=time.time(); M1=city(1);M0=city(0); print('三角',len(M1.T),len(M0.T),round(time.time()-t0,1))
    for t,m,k in((5.0,M0,.30),(7.5,M1,.16),(9.0,M1,.08)):
        p,q,roll,lens=P.cam(t); c=lookcam(p,q,lens,roll); wt=sea(c,t,bot='#010610',low='#031226',mid='#0A4668',top='#2A8AA0',ray=.35,rs=16)*(.30+k*1.5); t0=time.time(); im,z=draw(m,c,8,g0=srgb('#2F8CB8')*k*1.5,g1=1.15,sig=(1/150,1/290,1/330),wat=wt,sph=(0,0,CZ,250.),near=1.); im=im[...,:3]+wt*(1-im[...,3:4]); im=shell(im,c,g0=srgb('#7FC8E6')*k*.30,sig=(1/200,1/330,1/360)); print(t,round(time.time()-t0,2)); Image.fromarray(film(im,0,exp=.35,bloom=.2,con=1.12,sat=1.22)).save(f'still/city_{t}.jpg',quality=93)
