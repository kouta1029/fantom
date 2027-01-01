"""テンポ版のBGM。1拍0.5秒。カットの頭が拍に乗るので、文字と太鼓がそろう。 -> m/bgm.npy"""
import edl
src=open('/root/iz2/bgm2.py').read(); head=src[:src.index("c=lambda k:CUT")].replace("from plan import *","from edl import END,FPS"); exec(head)
T0={l['id']:l['f0']/24 for l in edl.L}; T1={l['id']:(l['f0']+l['n'])/24 for l in edl.L}
# 場面の勢い(0〜1)
X={'6-1':.40,'6-1b':.44,'6-2':.58,'6-3':.64,'6-4':.80,'6-5':.70,'6-6':.52,'6-7':.58,'6-8':.76,'6-9':.66,'6-10':.44,'6-11':.42,'6-12':.62,'6-13':.56,'6-14':.42,'6-15':.46,'6-16':.44,'6-17':.56}
CH=[('D','D4 F4 A4','D2 A2'),('Bb','D4 F4 Bb4','Bb1 F2'),('F','C4 F4 A4','F2 C3'),('C','C4 E4 G4','C2 G2'),('D','D4 F4 A4','D2 A2'),('Bb','D4 F4 Bb4','Bb1 F2'),('G','D4 G4 Bb4','G2 D3'),('A','C#4 E4 A4','A1 E2')]
ARP={'D':'D4 A4 D5 F5 E5 D5 A4 F4','Bb':'Bb3 F4 Bb4 D5 C5 Bb4 F4 D4','F':'F4 A4 C5 F5 E5 C5 A4 F4','C':'C4 G4 C5 E5 D5 C5 G4 E4','G':'G3 D4 G4 Bb4 A4 G4 D4 Bb3','A':'A3 E4 A4 C#5 D5 C#5 A4 E4'}
up=lambda s,o:s[:-1]+str(int(s[-1])+o)
def ix(a):
    for l in edl.L:
        if T0[l['id']]<=a<T1[l['id']]: return X[l['id']],l['id']
    return 0,''
CUTS=[(TT-.10,TT+1)]      # 完全に止める所
# 弦の強さは場面の勢いをなぞる
pts=[]
for l in edl.L: a,b,x=T0[l['id']],T1[l['id']],X[l['id']]; pts+=[(a+.05,28+80*x),(b-.05,34+88*min(1,x+.10))]
vb.sw(*pts); va.sw(*[(p,v*.92) for p,v in pts]); ce.sw((0,112),(TT,112)); ba.sw((0,104),(TT,104)); hr.sw(*pts); ch.sw(*[(p,v*.9) for p,v in pts]); tr.sw(*pts); sh.sw((0,95),(TT,95))
n_=int(TT/.25); 
for i in range(n_):
    a=i*.25; x,k=ix(a+.01); r,hi,lo=CH[int(a//2)%8]; b8=i%8; seq=ARP[r].split()
    if x<=0: continue
    root=lo.split()[0]; calm=x<.38
    if not calm:      # 低い弦のきざみ
        q=(root if b8 in(0,1,3,4,6) else lo.split()[1]); ce.n(a,.17,up(root,1) if b8 in(2,5,7) else q if int(q[-1])>1 else up(q,1),52+44*x+(12 if b8%4==0 else 0)); b8 in(0,3,6) and pz.n(a,.3,up(root,1),46+34*x); b8%4==0 and ba.n(a,.42,root,58+36*x)
    ko.n(a,1.1,seq[b8],(46 if calm else 50+22*x)+(8 if b8 in(0,3,6) else 0)) if (not calm or b8 in(0,2,3,6)) else None
    if x>=.5 and k not in('6-1','6-1b','6-15'):      # 太鼓
        b8 in(0,3,6) and ta.n(a,.7,'A2' if b8==0 else 'C3',44+48*x+(12 if b8==0 else 0)); x>.7 and b8 in(2,5,7) and ta.n(a,.4,'E3',36+34*x)
        if x>.84: ta.n(a+.125,.3,'G3',30+30*x)
    if b8==0:
        d=2.05; vb.n(a,d,lo,60+30*x,0); x>.4 and va.n(a,d,hi,54+34*x,0); x>.68 and hr.n(a,d,lo.replace('1','2').split()[0],50+34*x,0); x>.8 and ch.n(a,d,hi.split()[-1]+' '+hi.split()[1],50+34*x,0)
def fill(b,n=4,st=.125,v=58):      # 切りかわりの直前の連打
    for j in range(n): ta.n(b-(n-j)*st,.3,'C3',v+j*12)
def boom(a,v=108,root='D'): ta.n(a,2.4,'A2',v,0); ta.n(a+.01,2.4,'E2',v-10,0); ti.n(a,2,root+'2',v-18,0); ba.n(a,1.4,root+'1',v-10,0)
HITS=[]
for l in edl.L:
    for t in l['tl']:
        a=(l['f0']+t['f0']+1)/24
        if t['h']==2: boom(a,104); HITS.append((a,2))
        elif t['h']==1: ta.n(a,1.4,'A2',78,0); HITS.append((a,1))
LS=dict((l['id'],l) for l in edl.L)
# 静かな場面でも和音が切れないよう、長い弦をいつも重ねて置く
for l in edl.L:
    if X[l['id']]<.46:
        for q_ in range(int(np.ceil(l['n']/24/2))): a=T0[l['id']]+2*q_; r_=CH[int(round(a/2))%8]; vb.n(a-.25,2.9,r_[2],70,0); va.n(a-.25,2.9,r_[1],52,0)
tr.n(T0['6-1']+3.6,3.0,'D4 A4',62,0); tr.n(T0['6-2']+.3,2.4,'C#4 D4 G4',74,0); tr.n(T0['6-8']+2.6,3.2,'D4 A4',78,0); tr.n(T0['6-14']+3.6,3.2,'C#4 D4 G4',58,0); tr.n(T0['6-17']+4.8,2.6,'D4 A4',66,0)
def sha(a,s):
    for q_,d,v in s: sh.bend(a-.02,a+.14,-.45,0); sh.n(a,d+.05,q_,v,0); d>.7 and sh.vib(a+.35,a+d,.14); a+=d
sha(T0['6-1']+.5,(('A4',.6,66),('C5',.5,68),('D5',2.4,72))); sha(T0['6-1b']+.7,(('F5',.7,70),('E5',.5,66),('D5',2.2,72))); sha(T0['6-5']+.3,(('D5',.5,72),('F5',.5,74),('A5',.7,80),('G5',.4,74),('F5',2.4,78))); sha(T0['6-11']+.3,(('A4',.5,68),('A#4',.4,68),('D5',2.6,74))); sha(T0['6-16']+.6,(('A5',.8,72),('F5',.6,70),('E5',.5,68),('D5',2.6,74)))
boom(T0['6-1b']+.02,112); vb.n(T0['6-1b']+.1,3.8,'D1 D2',92,0); fill(T0['6-2']+2.75)
for a in(4.15,5.50,7.15): fill(T0['6-3']+a+.36,3); boom(T0['6-3']+a+.38,96)
for i,a in enumerate((3.05,6.95,8.45,9.05,9.62)): boom(T0['6-4']+a,104 if i<2 else 92); 
for i,a in enumerate((.6,4.2)): hr.n(T0['6-4']+a,2.2,('D3 A3 D4','F3 C4 F4')[i],82,0); ch.n(T0['6-4']+a+.2,2.0,('F4 A4','A4 C5')[i],72,0)
for i,a in enumerate((.2,1.7,3.2,4.7)): hr.n(T0['6-5']+a,1.6,('D3 A3','F3 C4','G3 D4','A3 D4')[i],78+3*i,0)
boom(T0['6-8']+4.45,108); boom(T0['6-9']+3.7,96); boom(T0['6-12']+5.75,112); vb.n(T0['6-12']+5.9,2.4,'D1 D2',88,0)
for i,a in enumerate((3.2,3.83,4.10)): boom(T0['6-15']+LS['6-15']['sh'][1]['f0']/24+a,(96,100,112)[i])
ch.n(T0['6-15']+6.4,3.2,'D4 A4',62,0); vb.n(T0['6-15']+6.2,3.4,'D1 D2',90,0); ch.n(T0['6-17']+5.2,2.6,'D4 F4 A4',72,0); vb.n(T0['6-17']+5.2,2.7,'D1 D2',94,0)
for i in range(16): ko.n(T0['6-13']+.3+.45*i,1.3,'D4 A4 D5 F5 C4 G4 C5 E5 Bb3 F4 Bb4 D5 A3 E4 A4 D5'.split()[i],56)
tail=src[src.index("def flt(x,l"):src.index("# 場面ごとの大きさ")]; exec(tail)
t_=np.arange(L)/SR; w_=np.hanning(int(5*SR)); den=fftconvolve(np.ones(L),w_,'same'); lv=10*np.log10(np.maximum(fftconvolve((M**2).mean(0),w_,'same')/den,1e-9)); tg=np.interp(t_,*zip(*[((T0[l['id']]+T1[l['id']])/2,-28+6*X[l['id']]) for l in edl.L])); k_=int(3*SR); w2=np.hanning(k_)/np.hanning(k_).sum()
gn=np.clip(tg-lv,-14,14); gn=fftconvolve(np.pad(gn,k_,mode='edge'),w2,'same')[k_:-k_]; M*=10**(gn/20)      # 場面の境目で音量を段にせず、数秒かけて変える
g_=np.ones(L)
for a,b in CUTS: g_[int(max(0,a)*SR):int(b*SR)]=0
k_=int(.05*SR); g_=np.convolve(g_,np.hanning(k_)/np.hanning(k_).sum(),'same'); M*=g_
M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.22*np.tanh((np.abs(M)-.7)/.22)),M); np.save('m/bgm.npy',M.astype(np.float32)); print('最大',np.abs(M).max(),[(l['id'],round(20*np.log10(M[:,int(T0[l['id']]*SR):int(T1[l['id']]*SR)].std()+1e-9),1)) for l in edl.L])
