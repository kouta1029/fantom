from c_city import *
"""サムネイルA: 水の中の街と、暗い深海へ下りていくらせん。背景だけを描く(文字は fig/thumbs3.js)
使い方: RES=1440 python3 thumb_a.py 出力.png"""
E=lambda k,d:float(os.environ.get(k,d))
def cam():
    """街をほぼ真横から見て、らせんの下のほうは深みへ遠ざかるように、カメラだけ下へ向ける。あおり(shift)で画面に収める"""
    d,el,ti=E('D','1200'),math.radians(E('EL','13')),math.radians(E('TI','36')); p=np.array([0,-d*math.cos(el),CZ+d*math.sin(el)]); c=lookcam(p,p+np.array([0,math.cos(ti),-math.sin(ti)]),E('LENS','24'),0.); f=c.f*W; c.shift=(-(E('CX','.752')-.5),((E('CY','.335')-.5)*H+f*math.tan(ti-el))/W); return c
AM=np.array([1.0,.91,.24],np.float32)      # 窓の灯りを、小さく見ても暖かい色に
def two(M,c,bg,g0,g1,sig,n,**k):
    """外からの光と、窓の灯りを別々に描いて、灯りだけ色を寄せる"""
    im,z=draw(M,c,n,g0=g0,g1=0.,sig=sig,wat=bg,near=1.,**k); w,_=draw(M,c,n,g0=(0,0,0),g1=g1,sig=sig,wat=None,near=1.,**k); im=im.copy(); im[...,:3]+=w[...,:3]*AM; return im,z
def main_(out):
    c=cam(); t=2.; n=int(E('N','12'))
    bg=water(c,t,bot='#00040C',low='#021628',mid='#07406A',top='#2E9CC0',ray=.55,rs=22,turb=.10); sg=(1/900,1/1300,1/1400); sp_=(0,0,CZ,250.)
    # 街の後ろの海を明るくして、輪郭を浮かせる
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(xx-E('CX','.752')*W,(yy-E('CY','.335')*H)*.92)/H; bg=bg+(np.exp(-(r/.40)**2)*E('BG','.030'))[...,None]*srgb('#3FB6E0').astype(np.float32)+(np.exp(-(r/.85)**2)*.05)[...,None]*srgb('#2C8CC0').astype(np.float32)
    im,z=two(city(1),c,bg,srgb('#62C4E8')*E('G0','1.2'),E('G1','2.8'),sg,n,sph=sp_); a=im[...,3:4]; im=im[...,:3]+bg*(1-a)
    q,gz=draw(glass(),c,6,g0=srgb('#7FD4F2')*E('GK','.8'),sig=sg,sph=sp_,near=1.); b,gb=draw(glass(),c,6,g0=srgb('#7FD4F2')*E('GK','.8'),sig=sg,sph=sp_,near=1.,back=True); q=q*(gz<z*1.002)[...,None]; b=b*(gb<z*1.002)[...,None]; im=im*(1-q[...,3:4]*.05)+q[...,:3]+b[...,:3]*.6
    # らせん。深くなるほど水の色に沈む
    ex=E('EX','1300'); q,zq=two(tube_mesh('full'),c,bg*.8,srgb('#58BEE8')*1.0,E('G2','2.9'),(1/(ex*.8),1/(ex*1.05),1/(ex*1.1)),n)
    f=cv2.GaussianBlur((zq<z).astype(np.float32),(0,0),.6)[...,None]; f=np.where(a>.02,f,1.); im=im*(1-q[...,3:4]*f)+q[...,:3]*f
    P,D_,ph=beads(); g=glow(c,P,D_,np.tile(srgb('#FFC277')[None],(len(P),1)),2.4,ex,1.3,halo=1.1); im=im+g*np.where(a>.3,0,1.)
    im=haze(im,E('HZ','.18'),s=(14*H/720,46*H/720)); im=film(im,0,exp=E('EXP','.35'),bloom=.28,grain=.006,vig=.0,con=1.16,sat=1.30); cv2.imwrite(out,cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR))
if __name__=='__main__': main_(sys.argv[1])
