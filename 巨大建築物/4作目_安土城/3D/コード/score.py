"""全編で1本の曲。予告編(bgm.py)の楽譜の続きに、章の楽譜を足す。 python3 score.py 1,2.. -> m/film.npy"""
import sys,importlib
CH_=[int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '1').split(',')]
b=open('bgm.py').read();i=b.index('tail=src[');OFF=48.25
mods=[];o=OFF
for c in CH_: m=importlib.import_module(f'ch{c}');mods.append((c,o,m));o+=m.END/24
FULL_=o
REST_=b[i:]
b1=b[:i].replace('exec(head)',"exec(head)\nTT=FULL_+5;L=int(TT*SR);t=np.arange(L)/SR",1).replace("CUTS=[(TT-.12,TT+1)]","CUTS=[]").replace("(TT,","(OFF,");exec(b1)
LV=[((T0[l['id']]+T1[l['id']])/2,-28+6*X[l['id']]) for l in edl.L];LV[-1]=(LV[-1][0],-23.)
CHD={'Dm':('D2 A2','D4 F4 A4','D1'),'Dsus':('D2 A2','D4 G4 A4','D1'),'Bb':('Bb1 F2','D4 F4 Bb4','Bb0'),'Gm':('G1 D2','D4 G4 Bb4','G1'),'F':('F1 C2','C4 F4 A4','F1'),'C':('C2 G2','C4 E4 G4','C1'),'A':('A1 E2','C#4 E4 A4','A1'),'Am':('A1 E2','C4 E4 A4','A1'),'Eb':('Eb2 Bb2','Eb4 G4 Bb4','Eb1'),'D':('D2 A2','D4 F#4 A4','D1'),'G':('G1 D2','D4 G4 B4','G1'),'Edim':('E2 Bb2','E4 G4 Bb4','E1'),'5':('D2 A2','A3 D4 A4','D1')}
def bed(a,e,c,x=.3,hi=.0,trm=0.):
    """低い弦の持続音。前後が1.2秒重なるので、章や絵の境目で途切れない"""
    lo,h,r=CHD[c];d=e-a+1.2;ba.n(a,d,r.replace('0','1'),46+40*x,0);vb.n(a,d,lo,44+42*x,0);ce.n(a,d,lo.split()[1],44+34*x,0)
    if hi>0: va.n(a+.05,d,h,38+58*hi,0)
    if trm>0: tr.n(a+.05,d,h,34+60*trm,0)
def shaku(a,s,v=60):
    for q_,d in s: sh.bend(a-.02,a+.16,-.5,0);sh.n(a,d+.05,q_,v,0);d>.7 and sh.vib(a+.35,a+d,.13);a+=d
def koto(a,s,st=.5,v=50):
    for j,k in enumerate(s.split()): k!='-' and ko.n(a+j*st,1.8,k,v+(6 if j==0 else 0),.012)
def beat(a,e,st=1.,v=52,k='D2'):
    x=a
    while x<e-.05: ta.n(x,1.4,k,v,.004);x+=st
def swell(I_,a,pts): I_.sw(*[(a+p,v) for p,v in pts])
for c,o,m in mods:
    S0={p['id']:o+p['f0']/24 for p in m.P};E0={p['id']:o+(p['f0']+p['n'])/24 for p in m.P};m.score(globals(),S0,E0,o)
LV.append((FULL_+3,LV[-1][1]))
rest=REST_.replace("zip(*[((T0[l['id']]+T1[l['id']])/2,-28+6*X[l['id']]) for l in edl.L])","zip(*sorted(LV))").replace('m/bgm.npy','m/film.npy');rest=rest[:rest.index("print('最大'")];exec(rest);print('長さ',FULL_,'最大',np.abs(M).max())
