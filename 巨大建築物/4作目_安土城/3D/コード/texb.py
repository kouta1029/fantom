"""八角の部屋の壁の絵。釈迦と弟子の姿を線だけで（自作のイメージ）"""
import ch4;from ch4 import *
w,h=1024,900;n=fbm(4,6,5,w,h);c=np.zeros((h,w,3),F)+np.array([.80,.50,.15],F)*(.75+.5*n)[...,None];k=np.zeros((h,w),F);col=c.copy();A=np.zeros((h,w),F)
def man(x,y,s,main):
    q=(.55,.12,.05) if main else [(.12,.22,.16),(.30,.10,.07),(.12,.14,.26)][int(x)%3];body=np.array([(x-.95*s,y+1.0*s),(x-.62*s,y+.30*s),(x-.34*s,y-.12*s),(x+.34*s,y-.12*s),(x+.62*s,y+.30*s),(x+.95*s,y+1.0*s)]);cv2.fillPoly(col,[body.astype(np.int32)],q,cv2.LINE_AA);cv2.fillPoly(A,[body.astype(np.int32)],1.,cv2.LINE_AA)
    cv2.circle(col,(int(x),int(y-.48*s)),int(.30*s),(.86,.68,.46),-1,cv2.LINE_AA);cv2.circle(A,(int(x),int(y-.48*s)),int(.30*s),1.,-1,cv2.LINE_AA);cv2.circle(k,(int(x),int(y-.48*s)),int((.62 if main else .46)*s),.8,max(2,int(.03*s)),cv2.LINE_AA)
    if main: cv2.ellipse(col,(int(x),int(y-.78*s)),(int(.24*s),int(.15*s)),0,0,360,(.03,.05,.12),-1);cv2.ellipse(A,(int(x),int(y-.78*s)),(int(.24*s),int(.15*s)),0,0,360,1.,-1)
    for a in(-.5,-.18,.18,.5): stroke(k,[(x+a*.5*s,y-.05*s),(x+a*.9*s,y+.45*s),(x+a*1.7*s,y+.98*s)],.022*s,.012*s,.9)
    stroke(k,[(x-.10*s,y-.47*s),(x-.05*s,y-.46*s),(x-.01*s,y-.47*s)],2,1.4,.9);stroke(k,[(x+.10*s,y-.47*s),(x+.05*s,y-.46*s),(x+.01*s,y-.47*s)],2,1.4,.9)
for i,(x,y) in enumerate(((130,640),(300,560),(720,560),(895,640),(215,770),(810,770))): man(x,y,125,False)
man(512,520,250,True);col=col*.35+np.array([.36,.17,.07],F)*.65;a=(cv2.GaussianBlur(A,(0,0),1.5)*.50*np.clip(.3+fbm(7,9,8,w,h),0,1))[...,None];c=c*(1-a)+col*a;k=np.clip(k*(.6+.6*fbm(3,60,50,w,h)),0,1);c=c*(1-.88*k[...,None]);cv2.imwrite('tx/butu.png',(np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1])
P_=[painting(q) for q in('ume','tori','ryu','tora')];V=[]
for k_,c_,a_ in P_: g=np.zeros((PH,PW,3),F)+np.array([.80,.52,.17],F);g=g*(1-a_[...,None])+c_*a_[...,None];g=g*(1-.94*k_[...,None]);V.append(cv2.resize(g,(960,282)))
V=np.vstack([np.hstack(V[:2]),np.hstack(V[2:])]);b=cv2.resize(c,(641,564));cv2.imwrite('o/TX.png',(np.clip(np.hstack([V,b]),0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1])
