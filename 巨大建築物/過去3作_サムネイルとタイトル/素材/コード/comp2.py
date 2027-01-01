from comp import *
S2='/mnt/project-files/2作目_オーシャンスパイラル/サムネイル案/素材/'; S3='/mnt/project-files/3作目_古代の出雲大社/投稿用/サムネイル素材/'
def oa(*_):
    f,a=rd(O+'oa1_h.png'); c,b=rd(O+'oa2_h.png'); wl=.184; r=.0022*np.sin(X*90)+.0014*np.sin(X*233+1); wt=Y>wl+r; d=np.clip((Y-wl)/(1-wl),0,1)
    s=grad([(0,'#2A6CB8'),(.10,'#8CBCE4'),(wl,'#FFE0B8')]); cl=fb(5,22,8); m=(sm(.5,.8,cl)*.8)[...,None]; s=s*(1-m*.7)+hx('#FFF2E4')*m*.7
    wa=grad([(0,'#2FC0E8'),(.10,'#1590CE'),(.35,'#0A559A'),(.7,'#05285C'),(1,'#02102C')],d.ravel().reshape(H,W)[:,0]) if 0 else np.stack([np.interp(d,[0,.10,.35,.7,1],[hx(h)[i] for h in('#38C4EA','#1590CE','#0A559A','#05285C','#02102C')]) for i in range(3)],-1).astype(np.float32)
    ang=np.arctan2(X-.42,Y+.35); ray=np.interp(ang.ravel(),np.linspace(-1.6,1.6,420),cv2.GaussianBlur(np.random.default_rng(4).random((1,420)).astype(np.float32),(0,0),2.6)[0]).reshape(H,W); ray=np.clip((ray-ray.min())/(ray.max()-ray.min())-.4,0,1)*np.exp(-d*3.2); wa=wa+ray[...,None]*hx('#7FE4FF')*.42
    air=f*1.12*a+s*(1-a); lum=f.mean(-1,keepdims=True); tint=np.stack([np.interp(d,[0,.15,.45,1],q) for q in((.55,.20,.06,.02),(.95,.62,.30,.12),(1.12,1.0,.68,.34))],-1).astype(np.float32)
    hz=(.12+.30*d)[...,None]; mt=lum*tint*1.25; mt=mt*(1-hz)+wa*hz; un=mt*a+wa*(1-a)
    x=np.where(wt[...,None],un,air); ln=np.exp(-((Y-wl-r)*H/3.2)**2)[...,None]; x=x*(1-ln*.8)+hx('#DFFBFF')*ln*.8
    b2=blur(b,1.2); g=blur(c*b,10)*1.1+blur(c*b,40)*1.6; g=g*(.22+.78*sm(.25,.33,Y))[...,None]; x=x*(1-b)+c*b*1.1*np.array([1,.95,.8],np.float32)+g*np.array([1,.72,.35],np.float32); save(sat(x,1.12),'bg_oa.png')
def ob(*_):
    import cv2
    c,_=rd(S2+'C.png'); bd,ba=rd(O+'ob1_h.png'); ar,aa=rd(O+'ob2_h.png'); k=.66; cx,cy,R=.7234,.528,.4935   # 元の球の中心(幅,高さ)と半径(高さ比)
    tx,ty=.6860,.4653; M=np.array([[k,0,tx*W-cx*W*k],[0,k,ty*H-cy*H*k]],np.float32); sp=cv2.warpAffine(c.copy(),M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); d=np.hypot((X-tx)*W,(Y-ty)*H)/H/(R*k); mk=(1-sm(.985,1.01,d))[...,None]
    w=grad([(0,'#03182C'),(.6,'#010A16'),(1,'#01060E')])+np.exp(-(d/1.7)**2)[...,None]*hx('#0E4A66')*.8; x=bd*1.1*ba+w*(1-ba); h=np.exp(-((Y-.77)/.05)**2)[...,None]; x=x*(1-h*.5)+w*h*.5
    sh=np.exp(-(((X-tx)*1.78/.42)**2+((Y-.83)/.05)**2))[...,None]; x=x*(1-sh*.5); x=x*(1-mk)+np.clip(sp*1.12-.0,0,1)*mk; x=x+blur(sp*mk*np.array([1,.8,.5],np.float32),50)*.28
    rg=blur(aa,14)*.35; x=x*(1-rg*.6)+hx('#FF2A10')*rg*.7; x=x*(1-aa)+ar*1.12*aa; save(sat(x,1.1),'bg_ob.png')
def oc(*_):
    c,_=rd(S2+'D/背景_文字なし.png'); p,a=rd(O+'oc_h.png'); dk=1-.62*sm(.52,.95,Y)[...,None]*(1-.0*X[...,None]); x=c*dk*1.05; x=x*(1-blur(a,18)*.45); x=x*(1-a)+p*1.12*a; save(sat(x,1.12),'bg_oc.png')
if __name__=='__main__': globals()[sys.argv[1]]()
