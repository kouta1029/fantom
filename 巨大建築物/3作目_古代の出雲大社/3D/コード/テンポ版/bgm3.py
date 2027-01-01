"""テンポ版のBGM。1拍0.5秒。カットの頭が拍に乗るので、文字と太鼓がそろう。 -> m/bgm.npy"""
import edl
src=open('/root/iz2/bgm2.py').read(); head=src[:src.index("c=lambda k:CUT")].replace("from plan import *","from edl import END,FPS"); exec(head)
T0={l['id']:l['f0']/24 for l in edl.L}; T1={l['id']:(l['f0']+l['n'])/24 for l in edl.L}
# 場面の勢い(0〜1)
X={'N-1':.62,'N-2':.55,'N-3':.7,'N-4':.9,'題':1.,'1-1':.35,'1-2':.45,'1-3':.72,'N-5':.18,'N-6':.42,'1-7':.5,'1-8':.66,'2-2':.5,'2-3':.62,'2-4a':.7,'無音':.35,'2-4b':.85,'2-6':.66,'2-7':.6,'2-8':.72,'2-9':.32,'2-10':.55,'2-11':.95,'3-1':.36,'3-2':.42,'3-3':.6,'3-4':.92,'3-5':.66,'3-6':.62,'3-7':.42,'3-8':.52,'3-9':.78,'3-10':.72,'3-11':.95}
CH=[('D','D4 F4 A4','D2 A2'),('Bb','D4 F4 Bb4','Bb1 F2'),('F','C4 F4 A4','F2 C3'),('C','C4 E4 G4','C2 G2'),('D','D4 F4 A4','D2 A2'),('Bb','D4 F4 Bb4','Bb1 F2'),('G','D4 G4 Bb4','G2 D3'),('A','C#4 E4 A4','A1 E2')]
ARP={'D':'D4 A4 D5 F5 E5 D5 A4 F4','Bb':'Bb3 F4 Bb4 D5 C5 Bb4 F4 D4','F':'F4 A4 C5 F5 E5 C5 A4 F4','C':'C4 G4 C5 E5 D5 C5 G4 E4','G':'G3 D4 G4 Bb4 A4 G4 D4 Bb3','A':'A3 E4 A4 C#5 D5 C#5 A4 E4'}
up=lambda s,o:s[:-1]+str(int(s[-1])+o)
def ix(a):
    for l in edl.L:
        if T0[l['id']]<=a<T1[l['id']]: return X[l['id']],l['id']
    return 0,''
CUTS=[(T1['3-11']-.30,TT+1)]      # 完全に止める所
# 弦の強さは場面の勢いをなぞる
pts=[]
for l in edl.L: a,b,x=T0[l['id']],T1[l['id']],X[l['id']]; pts+=[(a+.05,28+80*x),(b-.05,34+88*min(1,x+.10))]
vb.sw(*pts); va.sw(*[(p,v*.92) for p,v in pts]); ce.sw((0,112),(TT,112)); ba.sw((0,104),(TT,104)); hr.sw(*pts); ch.sw(*[(p,v*.9) for p,v in pts]); tr.sw(*pts); sh.sw((0,95),(TT,95))
n_=int(TT/.25); 
for i in range(n_):
    a=i*.25; x,k=ix(a+.01); r,hi,lo=CH[int(a//2)%8]; b8=i%8; seq=ARP[r].split()
    if x<=0 or k=='無音': continue
    root=lo.split()[0]; calm=x<.38
    if not calm:      # 低い弦のきざみ
        q=(root if b8 in(0,1,3,4,6) else lo.split()[1]); ce.n(a,.17,up(root,1) if b8 in(2,5,7) else q if int(q[-1])>1 else up(q,1),52+44*x+(12 if b8%4==0 else 0)); b8 in(0,3,6) and pz.n(a,.3,up(root,1),46+34*x); b8%4==0 and ba.n(a,.42,root,58+36*x)
    ko.n(a,1.1,seq[b8],(46 if calm else 50+22*x)+(8 if b8 in(0,3,6) else 0)) if (not calm or b8 in(0,2,3,6)) else None
    if x>=.5 and k not in('2-9',):      # 太鼓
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
for k in('N-4','題','1-3','2-3','2-11','3-4','3-6','3-10','3-11'): fill(T0[k])
a=T0['題']; boom(a,120); hr.n(a,1.9,'D3 A3 D4',104,0); vb.n(a,1.9,'D1 D2 A2',100,0); va.n(a,1.9,'D4 A4 D5 F5',92,0); ch.n(a,1.9,'A4 D5',96,0)
tr.n(T0['N-3'],T1['N-3']-T0['N-3'],'A3 D4 F4',76,0); tr.n(T0['2-4a'],T1['2-4a']-T0['2-4a']-.05,'A3 D4 E4 A4',98,0); tr.n(T0['1-8'],3.,'D4 A4',70,0); tr.n(T0['3-8']+2,3.2,'G3 D4',72,0); tr.n(T0['3-10']+1.6,T1['3-10']-T0['3-10']-1.6,'C#4 E4 A4',92,0)
boom(T1['無音']+.02,122); vb.n(T1['無音']+.02,3.,'D1 D2 A2',100,0)
for h in(.55,1.15,1.75): boom(T0['3-4']+h*(edl.L[[l['id'] for l in edl.L].index('3-4')]['sh'][1]['f0']/24)/(58/24),110)
for j in range(9): ko.n(T0['3-3']+.03+j*.135,1.,('D4 E4 F4 G4 A4 Bb4 C5 D5 F5').split()[j],78)
vb.n(T0['無音']-.3,2.1,'D2 A2',80,0); ba.n(T0['無音']-.2,1.9,'D1',78,0); va.n(T0['無音']-.3,2.0,'D4 A4',60,0)      # 3本が見える間も、低い和音は残す
def sha(a,s):
    for q,d,v in s: sh.bend(a-.02,a+.14,-.45,0); sh.n(a,d+.05,q,v,0); d>.7 and sh.vib(a+.35,a+d,.14); a+=d
sha(T0['1-1']+.5,(('A4',.5,70),('D5',1.4,78))); sha(T0['N-5']+.4,(('D5',.5,66),('C5',.4,62),('A4',1.6,70))); sha(T0['2-9']+.3,(('A4',.5,66),('C5',.5,66),('D5',1.8,72))); sha(T0['3-1']+.6,(('D5',.5,72),('E5',.35,70),('F5',.4,74),('D5',1.6,78))); sha(T0['3-7']+2.2,(('A4',.5,68),('G4',1.5,72)))
a=T1['2-11']; ch.n(T0['2-11'],4.6,'F4 A4 D5',84,0); hr.n(T0['2-11']+2.2,2.3,'D3 A3 D4',88,0)
for i in range(8): ha.n(T0['2-11']+2+i*.06,2,'D3 A3 D4 F4 A4 D5 F5 A5'.split()[i],70)
tail=src[src.index("def flt(x,l"):src.index("# 場面ごとの大きさ")]; exec(tail)
t_=np.arange(L)/SR; w_=np.hanning(int(5*SR)); den=fftconvolve(np.ones(L),w_,'same'); lv=10*np.log10(np.maximum(fftconvolve((M**2).mean(0),w_,'same')/den,1e-9)); tg=np.interp(t_,*zip(*[((T0[l['id']]+T1[l['id']])/2,-28+6*X[l['id']]) for l in edl.L])); k_=int(3*SR); w2=np.hanning(k_)/np.hanning(k_).sum()
gn=np.clip(tg-lv,-14,14); gn=fftconvolve(np.pad(gn,k_,mode='edge'),w2,'same')[k_:-k_]; M*=10**(gn/20)      # 場面の境目で音量を段にせず、数秒かけて変える
g_=np.ones(L)
for a,b in CUTS: g_[int(max(0,a)*SR):int(b*SR)]=0
k_=int(.05*SR); g_=np.convolve(g_,np.hanning(k_)/np.hanning(k_).sum(),'same'); M*=g_
M=np.where(np.abs(M)>.7,np.sign(M)*(.7+.22*np.tanh((np.abs(M)-.7)/.22)),M); np.save('m/bgm.npy',M.astype(np.float32)); print('最大',np.abs(M).max(),[(l['id'],round(20*np.log10(M[:,int(T0[l['id']]*SR):int(T1[l['id']]*SR)].std()+1e-9),1)) for l in edl.L])
