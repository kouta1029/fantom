import sys,time,json,cv2,numpy as np,subprocess,os
from see import rd
from flame import *
p,out,N0=sys.argv[1],sys.argv[2],int(sys.argv[3]);stills=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
L={k:rd(f'{p}_{k}.exr')[...,:3].copy() for k in('moon','f0','f1','f2','f3','f4','win')};sil=rd(p+'_sil.exr')[...,3]
HH,WW=sil.shape;W,H=1280,720;KP=WW/W;P=json.load(open(p+'_pts.json'));ow,oh=1920,1080;r=np.random.default_rng(3)
X,Y=np.meshgrid(np.arange(W,dtype=F),np.arange(H,dtype=F));YH=np.arange(HH,dtype=F)[:,None]/KP;up=lambda a:cv2.resize(a,(WW,HH),interpolation=cv2.INTER_CUBIC);bl=lambda f,s,q=4:cv2.resize(cv2.GaussianBlur(cv2.resize(f,(WW//q,HH//q),interpolation=cv2.INTER_AREA),(0,0),s*KP/q),(WW,HH))
# 夜空: 雲と煙の層
def fbm(seed,sx,sy):
    q=np.random.default_rng(seed);o=0
    for i in range(6): n=q.random((max(3,int(sy*2**i)),max(3,int(sx*2**i)))).astype(F);o=o+cv2.resize(n,(WW,HH),interpolation=cv2.INTER_CUBIC)*.55**i
    return (o-o.min())/(o.max()-o.min())
cl=fbm(4,3,4);sky=np.dstack([.006+.030*cl**2.2,.010+.040*cl**2.2,.022+.060*cl**2.2]).astype(F)*(.55+.6*(YH/H))[...,None]
st=up(cv2.GaussianBlur(((r.random((H,W))>.9995)*r.random((H,W))*.5).astype(F),(0,0),.55));sky+=cv2.GaussianBlur(st.astype(F),(0,0),.7)[...,None]*2*(1-cl[...,None])**2
base=L['moon']*.55*sil[...,None]+sky*(1-sil[...,None])

# 屋根の上へ抜けた火（軒先と棟）。画面上の線に沿って置く
def line(a,b,n,g,z):
    for i in range(n): t=(i+r.random())/n;P.append([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z,g])
ROOF=len(P);zc=min(q[2] for q in P)*1.05
line((.27,.60),(.41,.44),8,1,zc);line((.56,.44),(.76,.52),9,1.1,zc);line((.35,.43),(.43,.33),6,1.7,zc);line((.54,.34),(.67,.43),7,2,zc);line((.43,.33),(.57,.31),8,2.6,zc);line((.44,.24),(.56,.22),5,3.4,zc)
zs=np.array([q[2] for q in P]);zn=zs.min()
fire=Fire(W,H,2,buoy=.85,cool=.034,conf=.08);back=Fire(W,H,9,buoy=1.0,cool=.0165,conf=.06);ST=int(os.environ.get('ST','0'));PRE=60-ST;NZ=fire.noise(10);NZ2=fire.noise(7);emb=np.zeros((0,6),F);prev=1.
startg=[0,30,60,85,100];grow=lambda f,g:float(np.clip((f+100-startg[g])/110,0,1))
q0=r.random(len(P));amp=[r.random(3)*6.28 for _ in P]
enc=None if stills else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{ow}x{oh}','-r','24','-i','-','-c:v','libx264','-crf','13','-preset','medium','-pix_fmt','yuv420p',out+'.mp4'],stdin=subprocess.PIPE)
t0=time.time()
for f in range(-PRE,N0):
    NF=np.roll(NZ2,-f*6,0)
    src=np.zeros((H,W),F);sb=np.zeros((H,W),F);lv=np.zeros(5)
    for i,(x,y,z,g) in enumerate(P):
        a=grow(f,int(g))*(1 if i<ROOF else float(np.clip((f+20)/110,0,1)));a=np.clip(a*1.5-q0[i]*.5,0,1);fl=.75+.25*np.sin(f*.31+amp[i][0])*np.sin(f*.13+amp[i][1])
        if a<=0: continue
        s=zn/z;k=(.75+.9*q0[i])*(1.7 if i>=ROOF else 1);rx,ry=k*s*(12 if g<3 else 9)*(.4+.6*a),k*s*(14 if g<3 else 10)*(.4+.6*a);cx,cy=x*W,y*H
        x0,x1,y0,y1=int(max(0,cx-3*rx)),int(min(W,cx+3*rx)),int(max(0,cy-3*ry)),int(min(H,cy+3*ry));xx,yy=X[y0:y1,x0:x1],Y[y0:y1,x0:x1]
        q=src if i<ROOF else sb;q[y0:y1,x0:x1]=np.maximum(q[y0:y1,x0:x1],a*fl*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))*np.clip(.75+.55*NZ[(y0+f*7)%H:(y0+f*7)%H+1,x0:x1]+.45*NF[y0:y1,x0:x1],0,1.3));lv[int(g)]+=a*fl*(i<ROOF)
    for _ in range(2): fire.step(src,.75);back.step(sb,.75)
    # 火の粉
    k=int(6+22*grow(f,2));hot=np.argwhere(np.maximum(fire.T,back.T)[::4,::4]>.5)
    if len(hot): h=hot[r.integers(0,len(hot),k)]*4;emb=np.vstack([emb,np.column_stack([h[:,1],h[:,0],r.normal(0,1.2,k),r.normal(-3,1.5,k),r.uniform(.05,1,k)**2.2,r.uniform(30,110,k)]).astype(F)])
    if len(emb):
        ix=np.clip(emb[:,0].astype(int),0,W-1);iy=np.clip(emb[:,1].astype(int),0,H-1);emb[:,2]+=.2*((fire.u+back.u)[iy,ix]*.8-emb[:,2])+r.normal(.06,.35,len(emb));emb[:,3]+=.2*((fire.v+back.v)[iy,ix]*.8-1.3-emb[:,3])+r.normal(0,.3,len(emb));emb[:,:2]+=emb[:,2:4];emb[:,5]-=1;emb=emb[(emb[:,5]>0)&(emb[:,1]>-20)]
    if f<ST or (stills and f not in stills): continue
    n=np.array([sum(1 for q in P[:ROOF] if q[3]==g) for g in range(5)]);lv=lv/n;j=.88+.12*np.sin(f*.9)*np.sin(f*.37)+r.normal(0,.03)
    I=base+sum(L[f'f{g}']*lv[g]*j*1.25 for g in range(5))+L['win']*.32*float(lv.mean())
    gl=0
    for Q,m in((back,(1-sil)[...,None]),(fire,1.)):
        T,S=np.clip(up(Q.T),0,None),np.clip(up(Q.S),0,None);C=color(T);g0=bl(C,26,4)+.7*bl(C,90,8);gl=gl+g0
        sm=1-np.exp(-np.clip(S-.03,0,None)*(2.6 if Q is back else .35));hl=bl(C,60,8);lum=np.dstack([.012+hl[...,0]*.20,.011+hl[...,1]*.15,.014+hl[...,2]*.12])*(.55+.7*np.clip(S,0,1))[...,None]
        a=np.clip(T*1.7,0,1)[...,None]*.8;J=(I*(1-.88*sm[...,None])+lum*sm[...,None])*(1-a)+C*.9;I=I*(1-m)+J*m
        if Q is back: I=I+bl(C,45,8)*.035*sil[...,None]
    T=np.maximum(up(fire.T),up(back.T)*(1-sil))
    e=np.zeros((HH,WW,3),F)
    for x,y,vx,vy,b,l in emb: cv2.line(e,(int(x*KP*8),int(y*KP*8)),(int((x-vx*.6)*KP*8),int((y-vy*.6)*KP*8)),(float(5*b),float(2.1*b*min(1,.45+l/90)),float(.35*b)),2,cv2.LINE_AA,3)
    I=I+e+cv2.GaussianBlur(e,(0,0),1.6*KP)*.9+gl*.055
    I=I+(bl(np.clip(I-.9,0,None),12,4)*.35)
    z=1+.085*(f/N0) if N0>10 else 1;hz=np.clip(bl(T,18,4)*2,0,1)*1.3;w=WW/(1.02*z);h=w*oh/ow;x0,y0=(WW-w)/2,(HH-h)*(.5-.35*(z-1))
    mx,my=np.meshgrid(np.linspace(x0,x0+w-1,ow,dtype=F),np.linspace(y0,y0+h-1,oh,dtype=F));ns=np.roll(fire.N[0],(-f*5)%H,0);dx=cv2.remap(up(ns)*hz,mx,my,1)*KP
    I=cv2.remap(I.astype(F),mx+dx,my+dx*.6,cv2.INTER_CUBIC);v=1-.42*(((np.arange(ow)-ow/2)/ow)[None]**2+((np.arange(oh)-oh/2)/oh)[:,None]**2)*2
    I=np.clip(I,0,None)*v[...,None]*1.15;A,B_,Cc,D,E=2.51,.03,2.43,.59,.14;I=np.clip(I*(A*I*.62+B_)/(I*(Cc*I*.62+D)*1+E),0,1) if False else 1-np.exp(-I*1.05)
    # 明るい所を白でなく黄に寄せる
    I=np.clip(I,0,1)**(1/2.2);I=I+(I-.5)*.10*(1-(2*I-1)**2);I+=cv2.GaussianBlur(r.normal(0,1,(oh,ow)).astype(F),(0,0),.6)[...,None]*.017
    im=(np.clip(I,0,1)*255).astype(np.uint8)[...,::-1]
    if stills: cv2.imwrite(f'{out}_{f}.png',im)
    else: enc.stdin.write(im.tobytes())
if enc: enc.stdin.close();enc.wait()
print('秒',time.time()-t0,(time.time()-t0)/(N0+PRE))
