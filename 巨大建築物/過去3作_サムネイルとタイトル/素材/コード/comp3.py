from comp2 import *
def ia(*_):
    c,a=rd(O+'ia_h.png'); s=grad([(0,'#0E2F66'),(.28,'#2F6BA8'),(.50,'#E8A468'),(.66,'#FFD79A'),(1,'#FFD79A')]); cl=fb(4,14,11); m=(sm(.50,.80,cl)*(1-sm(.55,.75,Y)))[...,None]; e=blur(cl,12); lit=np.clip(.5+7*(e-np.concatenate([e[:,:1].repeat(30,1),e[:,:-30]],1)),0,1)[...,None]; s=s*(1-m*.7)+(hx('#7C7FA0')*(1-lit)+hx('#FFD2A4')*lit)*m*.7
    x=c*a*1.08+s*(1-a); x=bloom(np.clip((x-.5)*1.12+.5,0,1.2),.86,.3); save(sat(x,1.12),'bg_ia.png')
def ib(*_):
    p=cv2.imread(S3+'背景_b_文字なし.png').astype(np.float32)/255; p=p[...,::-1]; h,w=p.shape[:2]; z=1.13; M=np.array([[z,0,-.035*w],[0,z,-.035*h]],np.float32); c=cv2.warpAffine(p.copy(),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    l=c.mean(-1,keepdims=True); bl=blur(c,60); x=c+(c-bl)*.55; x=np.clip(x,0,1.2); x=x*1.18-.05; m=sm(.0,.22,.62-X)[...,None]*0+1
    # 建物にだけ、足元からの赤い火明かり風の光を足さず、月明かりを強める
    g=np.exp(-(((X-.30)*1.78/.5)**2+((Y-.45)/.45)**2))[...,None]; x=x*(1+.40*g); dust=fb(5,7,21); d=(sm(.35,.8,dust)*np.exp(-((Y-.90)/.13)**2)*np.exp(-((X-.30)/.30)**2))[...,None]; x=x*(1-d*.55)+hx('#A8BEE6')*d*.55; save(sat(np.clip(x,0,1),1.05),'bg_ib.png')
def ic(*_):
    c,a=rd(O+'ic_h.png'); s=grad([(0,'#060A18'),(.6,'#16284A'),(.80,'#3A5684'),(1,'#22304C')])+stars(12,500,1-sm(.4,.7,Y))*.8; r=np.exp(-(((X-.72)*1.78/.62)**2+((Y-.5)/.7)**2))[...,None]; s=s+hx('#3F6CB0')*r*.40; x=c*a*1.18+s*(1-a); f=fb(5,9,31); m=(sm(.3,.8,f)*np.exp(-((Y-.80)/.07)**2)*(1-a[...,0]))[...,None]; x=x*(1-m*.4)+hx('#7F9CCB')*m*.4; save(bloom(sat(x,1.08),.85,.3),'bg_ic.png')
if __name__=='__main__': globals()[sys.argv[1]]()
