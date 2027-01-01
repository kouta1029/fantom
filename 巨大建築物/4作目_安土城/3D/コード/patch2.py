s=open('flame.py').read()
s=s.replace("        s.T=np.clip(s.T-dt*s.c","        if s.t%3<dt: s.T=cv2.GaussianBlur(s.T,(0,0),.75)\n        s.T=np.clip(s.T-dt*s.c")
open('flame.py','w').write(s)
s=open('fire10.py').read()
s=s.replace("fire=Fire(W,H,2,buoy=1.0,cool=.017,conf=.10)","fire=Fire(W,H,2,buoy=.85,cool=.034,conf=.08);back=Fire(W,H,9,buoy=1.0,cool=.0165,conf=.06)")
s=s.replace("src=np.zeros((H,W),F);lv","src=np.zeros((H,W),F);sb=np.zeros((H,W),F);lv")
s=s.replace("        src[y0:y1,x0:x1]=np.maximum(src[y0:y1,x0:x1],","        q=src if i<ROOF else sb;q[y0:y1,x0:x1]=np.maximum(q[y0:y1,x0:x1],")
s=s.replace("(1.5 if i>=ROOF else 1)","(1.7 if i>=ROOF else 1)")
s=s.replace("for _ in range(2): fire.step(src,.75)","for _ in range(2): fire.step(src,.75);back.step(sb,.75)")
s=s.replace("hot=np.argwhere(fire.T[::4,::4]>.55)","hot=np.argwhere(np.maximum(fire.T,back.T)[::4,::4]>.5)")
s=s.replace("(fire.u[iy,ix]","((fire.u+back.u)[iy,ix]").replace("(fire.v[iy,ix]","((fire.v+back.v)[iy,ix]")
a=s.index("    T,S=fire.T,fire.S;C=color(T)");b=s.index("    e=np.zeros((H,W,3),F)")
s=s[:a]+'''    gl=0
    for Q,m in((back,(1-sil)[...,None]),(fire,1.)):
        T,S=Q.T,Q.S;C=color(T);g0=bl(C,26,4)+.7*bl(C,90,8);gl=gl+g0
        sm=1-np.exp(-np.clip(S-.03,0,None)*(1.5 if Q is back else .55));hl=bl(C,60,8);lum=np.dstack([.012+hl[...,0]*.20,.011+hl[...,1]*.15,.014+hl[...,2]*.12])*(.55+.7*np.clip(S,0,1))[...,None]
        a=np.clip(T*1.7,0,1)[...,None]*.8;J=(I*(1-.88*sm[...,None])+lum*sm[...,None])*(1-a)+C*.9;I=I*(1-m)+J*m
        if Q is back: I=I+bl(C,45,8)*.10*sil[...,None]
    T=np.maximum(fire.T,back.T*(1-sil))
'''+s[b:]
# 火は建物の裏の屋根線から
a=s.index("line((.29");b=s.index("\n",a)
s=s[:a]+"line((.30,.53),(.41,.44),5,1.1,zc);line((.58,.45),(.74,.50),5,1.3,zc);line((.36,.42),(.43,.33),4,1.8,zc);line((.55,.36),(.66,.42),4,2.2,zc);line((.43,.28),(.56,.27),4,3,zc)"+s[b:]
open('fire10.py','w').write(s)
