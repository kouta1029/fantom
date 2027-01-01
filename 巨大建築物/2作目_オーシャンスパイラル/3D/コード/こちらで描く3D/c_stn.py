from ras import *
from fx import *
import spiral as sp
from c_spiral import glow,haze
from spiral import hx
from c_mix import stk,flick,shake
from sea import *
from water import Dust,water
from c_gond import lookcam
"""3-12 球体の底の乗り場。床の丸窓の下に、らせんが底へ続く"""
@shot('3-12',13.0)
def s312():
    n=os.environ.get('SN','stn'); c=Cam(n); a=rd(n+'_lamp');b=rd(n+'_ring')[...,:3];g=rd(n+'_gond')[...,:3];r=rd(n+'_refl')[...,:3]; z=openz(rd(n+'_lamp','Depth'),a[...,3],c,(0,0,.02),(0,0,1)); st=stk(a,b,g,r); M=sp.build(b0=0,b1=190,seg=6,ar=32); nb=int(M.G.max())+1; D=Dust(900,((-5,5),(-5,7),(-14,-1.2)),3,v=(.02,.03,.05),size=(.003,.011))
    # 乗り場の+yを、らせんの角度al0の向きに合わせる
    al0=math.radians(178); ro=al0-math.pi/2; Rz=np.array([[math.cos(ro),-math.sin(ro),0],[math.sin(ro),math.cos(ro),0],[0,0,1]]); ZS=-486.; j=np.arange(nb)
    PJ,O,U_,T_=hx(np.linspace(0,190,761)*2*math.pi/sp.NB)
    def f(t,i):
        e=ease(min(1,t/13.4)); sx,sy=shake(t*.5,.004,6); d=(.10*e+sx,.42*e+sy,.95*e); pt_=-.020*e; q=dolly(st,z,c.lens,d,pitch=pt_,shift=c.shift,crop=1.03); al=np.clip(q[...,3:4],0,1); cm=c.move(d); 
        # dollyのpitchと同じ向きの変化を、外の景色のカメラにも入れる
        R=c.R@np.array([[1,0,0],[0,math.cos(pt_),math.sin(pt_)],[0,-math.sin(pt_),math.cos(pt_)]]); m=np.eye(4); m[:3,:3]=Rz@R; m[:3,3]=Rz@cm.p+np.array([0,0,ZS]); c2=Cam(m=m,lens=c.lens*1.03,shift=(c.shift[0]*1.03,c.shift[1]*1.03))
        bg=np.ones((H,W,3),np.float32)*srgb('#010812')*np.linspace(1.6,.5,H)[:,None,None].astype(np.float32); on=np.clip((t-3.55-j/190*2.6)/.35,0,1); off=1-.62*ss(6.6,7.6,t); w=(.035+on*(1+.9*np.exp(-((t-3.75-j/190*2.6)/.22)**2)))*off
        sea_,zz=draw(M,c2,8,gain=w,g0=srgb('#0E3A60')*(.10+.12*ss(3.4,6,t)),g1=1.9,sig=(1/1500,1/1700,1/1800),wat=bg,near=1.); sea_=sea_[...,:3]+bg*(1-sea_[...,3:4])
        # 灯りがつく先頭と、下から上がってくるゴンドラの光
        k=(t-3.55)/2.6*190
        P=[];C=[]
        if 0<k<215: P.append(hx(min(k,189)*2*math.pi/sp.NB)[0]);C.append(srgb('#D6F4FF')*3.2*(1 if k<190 else max(0,1-(k-190)/25)))
        u=ss(6.2,8.7,t); 
        if t>6.2 and u<1: bb=lerp(96,2,u); cc,oo,uu,tt=hx(bb*2*math.pi/sp.NB); P.append(cc+oo*(sp.TR+4));C.append(srgb('#FFD9A0')*5.)
        if P: P=np.array(P); sea_=sea_+glow(c2,P,np.tile([[0,0,1.]],(len(P),1)),np.array(C),13.,900.,2.2,front=np.ones(len(P)),halo=1.6)
        sn=D.draw(cm,t,lit=lambda p:np.full(len(p),.10),near=2.)[...,None]*srgb('#CDEBF5'); sea_=haze(sea_+sn,.35)
        la=(1-.50*ss(2.3,3.7,t))*flick(t,1,.02); gd=ss(8.28,8.42,t)*(1-.35*math.exp(-max(0,t-8.42)*9)*abs(math.sin((t-8.3)*42))); rg=.95+.25*ss(3.4,4.2,t)
        im=q[...,:3]*la*np.array([1.,.97,.92],np.float32)*1.0+q[...,4:7]*rg*.50+q[...,7:10]*gd*1.0; gl=1-al; im=im+gl*(sea_*.96+np.minimum(q[...,10:13],.9)*.011*la)
        # 光り出したらせんが、手すりや人の縁をほのかに照らす
        im=im+q[...,4:7]*.9*ss(3.7,5.6,t)*off*srgb('#FFC68A'); return film(im,i,exp=1.02,bloom=.20,con=1.10,sat=1.08)
    return f
if __name__=='__main__': main()
