from ras import *
from c_gond import lookcam
"""らせんの管。半径300m、1周400m下る。40の区画で1周、7周半"""
RAD=300.;PIT=400.;TR=16.;NB=40;TURN=7.5;Z0=-500.
def hx(ph):
    """角度→中心、外向き、上向き、進む向き"""
    ph=np.asarray(ph,float); c=np.stack([RAD*np.cos(ph),RAD*np.sin(ph),Z0-PIT*ph/(2*math.pi)],-1); o=np.stack([np.cos(ph),np.sin(ph),0*ph],-1); t=np.stack([-RAD*np.sin(ph),RAD*np.cos(ph),0*ph-PIT/(2*math.pi)],-1); t/=np.linalg.norm(t,axis=-1,keepdims=True); return c,o,np.cross(o,t)*-1*-1,t
def tube(M,ph,th,r,f,c0,c1,uv=None,p4=(9.,3.4,.86,1.),g=None,a=(.32,.32,.31),dr=None):
    """角度の列phと、まわりの角度thの格子。r(ph,th)"""
    P,Tt=np.meshgrid(ph,th,indexing='ij'); c,o,u,t=hx(P); d=o*np.cos(Tt)[...,None]+u*np.sin(Tt)[...,None]; V=c+d*np.broadcast_to(r,P.shape)[...,None]; n,m=P.shape; i=np.arange(n-1)[:,None]*m+np.arange(m-1)[None]; q=np.stack([i,i+1,i+m+1,i+m],-1).reshape(-1,4); T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); V=V.reshape(-1,3); L=math.hypot(RAD,PIT/(2*math.pi)); U=np.stack([P*L,Tt*TR],-1).reshape(-1,2) if uv is None else uv.reshape(-1,2); 
    nv=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1); 
    s=(np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]])*d.reshape(-1,3)[T[0,0]]).sum(); T=T if s>0 else T[:,::-1]
    M.add(V,T,f,c0.reshape(-1,3) if np.ndim(c0)>1 else c0,c1.reshape(-1,3) if np.ndim(c1)>1 else c1,uv=U[T],p4=p4,g=np.tile(np.repeat(g,m-1),2) if g is not None and np.ndim(g) else (0 if g is None else g),n=d.reshape(-1,3),a=a)
def build(b0=0,b1=300,seg=8,ar=40,win=1.,light=1.,frac=.86,seed=0,detail=1):
    """区画b0〜b1のらせん。C0=水の弱い光、C1=灯りで照らされた分"""
    M=Mesh(); da=2*math.pi/NB; L=math.hypot(RAD,PIT/(2*math.pi))*da; al=np.array([.34,.335,.32]); warm=srgb('#FFC27A'); cy=srgb('#8FE0FF'); g=1.6/L
    th=np.linspace(0,2*math.pi,ar+1); deg=np.degrees(th)
    # 灯りの帯に近いほど明るい。区画の継ぎ目の灯りからも照らされる
    kin=np.exp(-(np.clip(np.abs(deg-182)-33,0,None)/26)**1.2); kout=np.exp(-(np.clip(np.minimum(np.abs(deg-346),np.abs(deg+14))-19,0,None)/26)**1.2)
    sp=np.concatenate([[g*.5,g*.95],np.linspace(g*1.4,1-g*1.4,seg),[1-g*.95,1-g*.5]]); rr=np.array([TR-1.1,TR-.15]+[TR]*seg+[TR-.15,TR-1.1]); 
    ph=np.concatenate([(b+sp)*da for b in range(b0,b1)]); R=np.tile(rr,b1-b0)[:,None]; sv=np.tile(sp,b1-b0)[:,None]; lam=np.exp(-((sv*L)/7)**2)+np.exp(-(((1-sv)*L)/7)**2); lk=np.exp(-((deg-200)/60)**2)[None]
    c1=al*((kin[None]*.050+kout[None]*.032)[...,None]*warm+(lam*lk*.16)[...,None]*srgb('#DDEBFF')*.8+.0035); c0=al*(.35+.65*np.sin(th).clip(-.3,1))[None,:,None]*np.ones((len(ph),1,3)); gr=(R<TR-.5); c1=np.where(gr[...,None],c1*.25,c1); c0=np.where(gr[...,None],c0*.35,c0)
    bi=np.repeat(np.arange(b0,b1),len(sp)); 
    # 区画の間はつながないで、暗い溝の筒を別に置く
    tube(M,ph,th,R,16,c0,c1*light,g=np.repeat(bi[:-1],1)); 
    # 窓の帯(内向き5段を3段+2段、外向き3段)
    for a0,rows,fr in((150,3,frac),(193,2,frac),(-34,3,frac*.9)):
        tt=np.radians(np.linspace(a0,a0+rows*12.2,rows*3+1)); s2=np.linspace(g*1.9,1-g*1.9,seg+1); 
        for b in range(b0,b1):
            p=(b+s2)*da; P,Tt=np.meshgrid(s2,tt,indexing='ij'); uv=np.stack([(P-g*1.9)/(1-g*3.8)*5*9.,(Tt-tt[0])*TR/(math.radians(12.2)*TR)*3.4+3.4*(0 if a0==150 else 3 if a0==193 else 7)],-1); tube(M,p,tt,TR+.12,2,al*.18,np.array([.010,.007,.004]),uv=uv,p4=(9.,3.4,fr,1.15*win),g=b+seed)
    js=np.arange(b0,b1+1)
    for b in js:
        p=b*da+np.array([-.75,.75])/L*da; cyn=(b%2==0); tube(M,p,th[::2] if ar>20 else th,TR+.75,4 if cyn else 0,al*.4,cy*(.85 if cyn else 0)*light+al*.012,g=min(b,b1-1),a=(.2,.2,.2))
        for q in(p[0],p[1]): 
            c,o,u,t=hx(q); th2=th[::2]; d=np.cos(th2)[:,None]*o+np.sin(th2)[:,None]*u; V=np.concatenate([c+d*(TR+.75),c+d*(TR-1.2)]); m=len(th2); i=np.arange(m-1); T=np.concatenate([np.stack([i,i+1,i+1+m],1),np.stack([i,i+1+m,i+m],1)]); M.add(V,T,1,al*.2,al*.02,a=(.2,.2,.2))
    if detail:
        c,o,u,t=hx(js*da); lp=c+(o*math.cos(math.radians(204))+u*math.sin(math.radians(204)))*(TR+1.7); P,_=boxes(lp,np.full((len(js),3),1.5)); v,T=quads(P.reshape(-1,4,3)); M.add(v,T,1|4,(.02,.02,.02),srgb('#EAF6FF')*2.6*light,g=np.tile(np.repeat(np.minimum(js,b1-1),6),2))
        # 外側の送水管と、斜めの支え
        n=(b1-b0)*4; pp=np.linspace(b0,b1,n+1)*da; c,o,u,t=hx(pp); w=c+(o*math.cos(.62)+u*math.sin(.62))*(TR+11.5); q=bars(w[:-1],w[1:],2.1,10); v,T=quads(q.reshape(-1,4,3)); M.add(v,T,0,al*.45,al*.012,a=(.30,.30,.30))
        th3=(.62-.45,.62+.45); A=[];B=[]
        for a_ in th3: 
            e=c+(o*math.cos(a_)+u*math.sin(a_))*TR; A+=[w[::2],w[::2][:-1]];B+=[e[::2],e[2::2]]
        q=bars(np.concatenate(A),np.concatenate(B),.42,4); v,T=quads(q.reshape(-1,4,3)); M.add(v,T,0,al*.4,al*.010,a=(.30,.30,.30))
        rb=w[::20]+np.array([0,0,3.2]); P,_=boxes(rb,np.full((len(rb),3),1.3)); v,T=quads(P.reshape(-1,4,3)); M.add(v,T,1|4,(0,0,0),np.array([2.6,.10,.06])*light)
    return M.done()
if __name__=='__main__':
    from PIL import Image
    t0=time.time(); M=build(); print('三角',len(M.T),round(time.time()-t0,1)); M.save('/home/claude/bl/lay/spiral.npz')
    bg=np.ones((H,W,3),np.float32)*srgb('#020A16')
    for n,(p,q,l,r) in dict(a=((250,-60,-505),(-60,170,-900),24,.1),b=((0,-3300,-1500),(0,0,-1950),30,0),c=((20,10,-3000),(0,0,-1000),18,0)).items():
        c=lookcam(p,q,l,r) if n!='c' else lookcam(p,(5,60,-1000),l,0); t0=time.time(); im,z=draw(M,c,8,g0=srgb('#0B3A66')*.10,g1=1.,sig=(1/330,1/470,1/520) if n!='b' else (1/3000,1/4500,1/5000),wat=bg,near=1.); print(n,round(time.time()-t0,2)); im=im[...,:3]+bg*(1-im[...,3:4]); Image.fromarray(film(im,0,exp=.6,bloom=.2)).save(f'still/sp_{n}.jpg',quality=93)
