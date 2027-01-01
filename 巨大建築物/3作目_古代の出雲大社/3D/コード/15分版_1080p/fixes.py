FIX=[("wbase()[y0:y0+H]","wbase()[IP(y0):IP(y0)+HH]"),("slice(y0,y0+H)","slice(IP(y0),IP(y0)+HH)"),("x0,x1=int(x-hw-12),int(x+hw+13)","x0,x1=IP(x-hw-12),IP(x+hw+13)"),
("m[:, :664]=0; m[:78]=0;","m[:, :IP(664)]=0; m[:IP(78)]=0;"),("m[611:]=0; ys=np.where(m[:,700:1180].max(1)>.5)[0]; return m,int(ys.min())","m[IP(611):]=0; ys=np.where(m[:,IP(700):IP(1180)].max(1)>.5)[0]; return m,int(ys.min()/KP)"),
("np.roll(q,5,0),(0,0),6)","np.roll(q,8,0),(0,0),6)"),("im[650:]*=.6","im[IP(650):]*=.6"),
("m[Y-9:Y+4,int(X(1200)):int(X(1200)+(X(1600)-X(1200))*q)]","m[IP(Y-9):IP(Y+4),IP(X(1200)):IP(X(1200)+(X(1600)-X(1200))*q)]"),
("o[g+1:]=0","o[IP(g+1):]=0"),("(0,0),2.5),(5,-4),(0,1))","(0,0),2.5),(8,-6),(0,1))"),("(0,0),3.5),(0,-7),(0,1))","(0,0),3.5),(0,-10),(0,1))"),
("yuhi(M,l,H,W,","yuhi(M,l,HH,WW,"),]
FIX+=[("cv2.Canny(q,26,60),cv2.Canny(d,14,34)","cv2.Canny(q,17,40),cv2.Canny(d,9,23)"),("c=cv2.Canny(q,34,92)","c=cv2.Canny(q,23,61)")]
FIX+=[(f"(Z<{t}).astype(np.float32)",f"_sa(Z<{t})") for t in("900","2500","4500","2.6e4")]
FIX+=[("LK.seafog((I*(1.25 if p=='V' else 1.),al","LK.seafog((I*al[...,None]*(1.25 if p=='V' else 1.),al"),("LK.dawn((I,al,np.where","LK.dawn((I*al[...,None],al,np.where")]
FIX+=[("return LK.night((I,al,Z)","return LK.night((I*al[...,None],al,Z)")]
