"""1章のBGM。楽譜をコードで書き、録音をもとにした楽器の音(FluidR3 / MuseScore General、MITライセンス)で鳴らす。 -> bgm.wav"""
import numpy as np,struct,subprocess,os,wave
from scipy.signal import fftconvolve,butter,sosfiltfilt
from plan import *
SR=48000; TT=END/24; L=int(TT*SR); t=np.arange(L)/SR; os.makedirs('m',exist_ok=True); rng=np.random.default_rng(21)
MS='/usr/share/sounds/sf3/MuseScore_General.sf3'; FL='/usr/share/sounds/sf2/FluidR3_GM.sf2'
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def p(s):
    a=N[s[0]]; i=1
    while s[i] in '#b': a+=1 if s[i]=='#' else -1; i+=1
    return a+12*(int(s[i:])+1)
class I:
    """1つの楽器。時刻は秒で書く"""
    all=[]
    def __init__(s,name,prog,sf,gain,pan,wet,lo=30,hi=16000): s.__dict__.update(name=name,prog=prog,sf=sf,gain=gain,pan=pan,wet=wet,lo=lo,hi=hi,ev=[]); I.all.append(s)
    def n(s,a,d,q,v,jit=.008):
        for x in(q.split() if isinstance(q,str) else q):
            k=p(x) if isinstance(x,str) else x; b=max(0,a+rng.normal(0,jit)-{48:.05,49:.14,44:.05,42:.05,52:.18}.get(s.prog,0)); s.ev+=[(b,1,bytes([0x90,k,int(np.clip(v+rng.normal(0,2.5),1,127))])),(b+d,0,bytes([0x80,k,0]))]
    def sw(s,*pts):
        """強さのうねり (秒,0-127)..."""
        T,V=zip(*pts)
        for x in np.arange(T[0],T[-1]+.01,.06): s.ev.append((x,.5,bytes([0xB0,11,int(np.clip(np.interp(x,T,V),0,127))])))
    def bend(s,a,b,x0,x1):
        for i in range(13): s.ev.append((a+(b-a)*i/12,.6,struct.pack('B',0xE0)+(lambda w:bytes([w&127,w>>7]))(int(np.clip(8192+4096*(x0+(x1-x0)*(i/12)**.7),0,16383)))))
    def vib(s,a,b,dep=.12,f=4.6):
        for x in np.arange(a,b,.03): w=int(8192+4096*dep*min(1,(x-a)/.5)*np.sin(2*np.pi*f*(x-a))); s.ev.append((x,.6,bytes([0xE0,w&127,w>>7])))
        s.ev.append((b+.02,.6,bytes([0xE0,0,64])))
    def render(s):
        def vl(x):
            o=[x&127]; x>>=7
            while x: o.insert(0,(x&127)|128); x>>=7
            return bytes(o)
        d=b'\x00\xff\x51\x03\x07\xa1\x20'+b'\x00'+bytes([0xC0,s.prog])+b'\x00\xb0\x07\x64\x00\xb0\x0b\x7f'; q=0
        for a,_,m in sorted(s.ev,key=lambda e:(round(e[0]*1000),e[1])): k=round(a*2000); d+=vl(max(0,k-q))+m; q=max(q,k)
        d+=b'\x00\xff\x2f\x00'; open(f'm/{s.name}.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,1000)+b'MTrk'+struct.pack('>I',len(d))+d)
        subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.6','-r',str(SR),'-T','wav','-O','float','-F',f'm/{s.name}.wav',s.sf,f'm/{s.name}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'm/{s.name}.wav','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).T.astype(float); y=np.zeros((2,L)); m=min(L,x.shape[1]); y[:,:m]=x[:,:m]; return y
va=I('高弦',48,MS,0,.42,.45,120,9000); vb=I('低弦',49,MS,0,.55,.40,40,6000); tr=I('トレモロ',44,MS,-5,.45,.45,150,8000); ce=I('チェロ',42,FL,-2,.58,.42,60,7000); ba=I('コントラバス',43,FL,-1,.5,.3,30,3000); ko=I('箏',107,FL,-3,.36,.40,90,12000); sh=I('尺八',77,FL,-7,.60,.60,200,7500); ha=I('ハープ',46,MS,-5,.68,.5,90,10000); pz=I('ピチカート',45,MS,-3,.45,.38,70,9000); ch=I('合唱',52,MS,-7,.5,.65,150,7000); hr=I('ホルン',60,MS,-6,.60,.5,60,6000); ta=I('太鼓',116,FL,-1,.5,.42,28,7000); ti=I('ティンパニ',47,MS,-3,.44,.45,30,5000)
c=lambda k:CUT[k][0]/FPS
c1,cH,c2,c3,c4,c5,c6,c7,c8=0.,SPL/FPS,c('1-2'),c('1-3'),c('1-4'),c('1-5'),c('1-6'),c('1-7'),c('1-8'); sl=c8+SOIL; up0,up1=c3+.9,c3+4.95
# --- 朝。神楽殿と拝殿、本殿 ---
va.sw((0,20),(2.2,62),(cH,70),(6.6,58),(c2,74),(12,66),(c3-.4,96),(c3,80)); vb.sw((0,24),(2.5,66),(c2,70),(12,68),(c3-.3,96),(c3,70))
for a,b,lo,hi in((0,cH+.3,'D2 A2','F3 A3 E4'),(cH,c2+.3,'Bb1 F2','F3 A3 D4'),(c2,12.1,'G2 D3','F3 Bb3 D4 A4'),(12.,c3-1.75,'A2 E3','G3 D4 E4'),(c3-1.8,c3+.15,'A2 E3','G3 C#4 E4')): vb.n(a,b-a,lo,64,0); va.n(a,b-a,hi,58,0)
ba.sw((0,60),(c3,95)); [ba.n(a,d,x,58,0) for a,d,x in((.0,3.7,'D2'),(cH,4.2,'Bb1'),(c2,3.8,'G1'),(12.,3.7,'A1'))]
def kot(a,step,seq,v=62,gain=0):
    for i,x in enumerate(seq.split()):
        if x!='.': ko.n(a+i*step,1.8,x.replace('+',' '),v+(6 if i%4==0 else 0)+gain*i/12)
kot(.45,.30,'D4 A4 D5 E5 . . F5 E5',66); kot(cH+.05,.42,'Bb3+F4 . D5 . A4 . . F4 . D4',56); kot(c2+.02,.42,'G3+D4 . Bb4 . A4 . D5 . . F5 . E5 D5 . A4 .',56); [ha.n(c3-1.75+i*.11,2.2,x,46+i*2) for i,x in enumerate('A2 E3 G3 C#4 E4 G4 A4 C#5 E5 G5 A5'.split())]
sh.sw((0,90),(c5,90)); 
def sha(a,seq):
    for x,d,v in seq: sh.bend(a-.02,a+.16,-.45,0); sh.n(a,d+.05,x,v,0); d>.8 and sh.vib(a+.45,a+d,.14); a+=d
sha(6.55,(('A4',.42,64),('D5',1.15,70))); sha(14.75,(('E5',.36,66),('A4',.95,68)))
# --- 言い伝え。48mの神殿が立ち上がる ---
b8=(up1-up0)/16                                    # 8分音符
vb.sw((c3+.05,58),(up0,70),(up1-.1,122),(up1+.2,127),(up1+1.6,104),(c4-.25,70),(c4+.1,20)); va.sw((c3+.05,44),(up0,60),(up1-.1,118),(up1+.2,127),(up1+1.6,100),(c4-.2,60),(c4+.1,10))
for i,(lo,hi,ro) in enumerate((('D2 A2','F3 A3 D4','D'),('F2 C3','F3 A3 C4 F4','F'),('G2 D3','G3 Bb3 D4 G4','G'),('A2 E3','A3 C#4 E4 A4','A'))):
    a=up0+i*4*b8; vb.n(a,4*b8+.05,lo,72+i*8,0); va.n(a,4*b8+.05,hi,62+i*9,0); hr.n(a,4*b8,hi.split()[:2],44+i*12,0)
    for j in range(4): ce.n(a+j*b8,b8*.75,f'{ro}{3 if ro in"AG" else 3}',58+i*9+(10 if j==0 else 0)); pz.n(a+j*b8,.3,f'{ro}{2}',60+i*8); ko.n(a+j*b8+b8/2,.8,f'{ro}{5 if j%2 else 4}',50+i*8)
for i,v in((0,52),(4,60),(6,54),(8,70),(11,62),(12,80),(13,68),(14,84),(14.5,72),(15,92),(15.5,86)): ta.n(up0+i*b8,1.2,'C3' if i%4 else 'A2',v)
hr.sw((up0,50),(up1,118),(up1+1.4,104),(c4-.2,40),(c4+.1,10)); ch.sw((up0+2,20),(up1-.1,104),(up1+.4,120),(up1+1.7,96),(c4-.2,40),(c4+.1,5))
ch.n(up0+8*b8,8*b8,'D4 G4',60,0); D=c4-up1+.05; vb.n(up1,D,'D2 A2 D3',98,0); va.n(up1,D,'F#3 A3 D4 A4 D5',92,0); ch.n(up1,D,'A3 D4 F#4 A4',88,0); hr.n(up1,D,'D3 A3 D4',86,0); ba.n(up1,D,'D1 D2',88,0); ti.n(up1,2,'D2',92,0); ta.n(up1,2.5,'A2',108,0); ta.n(up1+.02,2.5,'E2',96,0)
for i,x in enumerate('D3 A3 D4 F#4 A4 D5 F#5 A5 D6'.split()): ha.n(up1+.02+i*.045,2.5,x,70)
# --- 図解。軽く、数えるように ---
b=(c5-c4)/20; vb.sw((c4+.15,30),(c4+1,44),(c5-.8,56),(c5,40)); va.sw((c4+.15,20),(c4+4,40),(c5-.5,60),(c5+.1,48))
for i in range(19):
    r='D G Bb A D'.split()[i//4]; pz.n(c4+.05+i*b,.35,f'{r}{2 if i%4==0 else 3}',58 if i%4==0 else 44); 
    if i%4 in(1,3): pz.n(c4+.05+i*b+b/2,.3,{'D':'A4','G':'D5','Bb':'F4','A':'E4'}[r],38)
kot(c4+.05+b/2,b,'D5 . A4 F4 . Bb4 . D5 F5 . D5 Bb4 . E5 C#5 A4 . . .',46); va.n(c4+8*b,8*b,'D4 F4',44,0); va.n(c4+16*b,4*b,'D4 A4',44,0)
for i in(0,8,16): ta.n(c4+.05+i*b,.9,'C3',42)
# --- 失われた建物。チェロの独奏 ---
vb.sw((c5,46),(c5+2,64),(c6-2,52),(c6+.2,20)); va.sw((c5+.1,30),(c5+3,60),(c6-2.4,54),(c6+.2,14)); e=(c6-c5)/4
for i,(lo,hi) in enumerate((('Bb1 F2','D4 F4 A4'),('G2 D3','D4 F4 Bb4'),('E2 Bb2','C#4 E4 G4'),('A2 E3','C4 E4 A4'))): vb.n(c5+i*e,e+.12,lo,60,0); va.n(c5+i*e,e+.12,hi,48,0)
ce.sw((0,100),(c5-.1,100),(c5+.2,70),(c5+1.4,108),(c5+4,92),(c5+6.4,104),(c6-.2,46),(c6+.2,100),(END/24,110)); a=c5+.15
for x,d,v in(('D4',1.25,74),('C4',.45,66),('Bb3',.95,72),('A3',.55,66),('G3',1.15,72),('Bb3',.5,66),('A3',.95,72),('G3',.35,62),('E3',2.3,70)): ce.n(a,d+.07,x,v,0); d>.9 and ce.vib(a+.3,a+d,.09,5.3); a+=d
sha(38.95,(('E5',.30,58),('D5',.28,56),('A4',1.0,62)))
# --- 石畳の赤い丸。静かな謎 ---
va.sw((c6+.25,16),(c6+3,44),(c7,58)); vb.sw((c6+.25,24),(c6+3,54),(c7,66)); vb.n(c6+.1,4.,'D2 A2',56,0); vb.n(c6+4.,c7-c6-3.8,'C2 G2',58,0); va.n(c6+.4,3.7,'A4 E5',38,0); va.n(c6+4.,c7-c6-3.8,'G4 Eb5',40,0)
kot(c6+.10,.47,'D4 Eb4 A4 . D5 . . A4 G4 Eb4 D4 . C5 . G4 .',54)
for a_ in(c6+.1,c6+4.): ha.n(a_,3,'D3 D4' if a_<c6+1 else 'C3 G3',44)
# --- 柱の太さ ---
u0,u1=c7+1.,c7+3.4; vb.sw((c7+.02,58),(u0,70),(u1,120),(u1+.6,96),(c8,66)); va.sw((c7+.02,44),(u0,56),(u1,112),(u1+.6,84),(c8,54)); vb.n(c7,u0-c7+.05,'Bb1 F2',62,0)
for i,(lo,hi) in enumerate((('Bb1 F2','D4 F4'),('C2 G2','E4 G4'),('D2 A2','F4 A4'))): a=u0+(u1-u0)*i/3 if i<2 else u1; dd=(u1-u0)/3 if i==0 else 2*(u1-u0)/3 if i==1 else c8-u1+.1; vb.n(a,dd+.05,lo,76+i*8,0); va.n(a,dd+.05,hi,66+i*8,0)
hr.sw((u0,40),(u1,110),(u1+1.4,70),(c8,20)); hr.n(u0,u1-u0,'F3 C4',64,0); hr.n(u1,c8-u1,'D3 A3 D4',74,0); ta.n(u0,1.5,'A2',78); ta.n(u1-.5,.8,'C3',62); ta.n(u1-.25,.8,'C3',74); ta.n(u1,2.2,'A2',98); ti.n(u1,2,'D2',76); kot(u0,.3,'F4 G4 A4 C5 D5 E5 F5 G5 A5',56,14)
# --- 地面の下へ ---
tr.sw((c8,14),(c8+2.5,50),(sl-.25,122),(sl,20)); tr.n(c8,3.,'A3 D4',60,0); tr.n(c8+2.9,sl-c8-2.95,'A3 Bb3 D4 Eb4',80,0); vb.sw((c8+.02,54),(c8+3,72),(sl-.15,118),(sl+.02,90),(sl+1.6,64),(TT,10)); vb.n(c8,3.,'D2 A2',62,0); vb.n(c8+2.9,sl-c8-2.9,'Eb2 Bb2',74,0)
k=0; a=c8+.25; st=.62
while a<sl-.2: ko.n(a,.9,'D4' if k%2 else 'A3',44+k*3); (ta.n(a,.8,'C3',34+k*4) if k%2==0 else None); a+=st; st=max(.17,st*.93); k+=1
ta.n(sl,3,'A2',104,0); ta.n(sl+.02,3,'E2',100,0); ti.n(sl,3,'D2',88,0); vb.n(sl,3.2,'D1 D2',84,0); ba.n(sl,3.1,'D1',90,0); ko.n(sl+1.05,2,'Eb5',40); ko.n(sl+1.6,2,'D5',36)
# ==== 鳴らして、並べる ====
def flt(x,lo,hi): return sosfiltfilt(butter(1,[lo,hi],'band',fs=SR,output='sos'),x)
n=int(3.4*SR); q=np.arange(n)/SR; H=[]
for s in(0,1):
    r=np.random.default_rng(70+s).normal(0,1,n); lo_=flt(r,120,1400)*np.exp(-q*2.0); hi_=flt(r,1400,6500)*np.exp(-q*3.6); h=(lo_*1.2+hi_)*np.clip((q-.018)/.03,0,1); H.append(h/np.sqrt((h**2).sum()))
M=np.zeros((2,L)); W=np.zeros((2,L)); lev={}
for s in I.all:
    y=s.render(); y=np.stack([flt(z,s.lo,s.hi) for z in y]); act=np.abs(y).max(0)>1e-3; r=np.sqrt(np.mean(y[:,act]**2)) if act.any() else 1; y*=10**(s.gain/20); g=np.array([np.sqrt(2*(1-s.pan)),np.sqrt(2*s.pan)])[:,None]; y*=g; M+=y*(1-.35*s.wet); W+=y*s.wet; lev[s.name]=round(20*np.log10(r)+s.gain,1); np.save(f'm/{s.name}.npy',y.astype(np.float32))
W=np.stack([fftconvolve(W[s],H[s])[:L] for s in(0,1)]); M=M+W*.9; print(lev)
# 場面ごとの大きさをそろえる(静かな所を持ち上げ、山は山のまま残す)
tg={'1-1':-25,'1-2':-25,'1-3':-20,'1-4':-27,'1-5':-24.5,'1-6':-27,'1-7':-22,'1-8':-22}; X=[];Y=[]
for k,(a,b) in CUT.items(): z=M[:,int(a*SR/24):int(b*SR/24)]; q=tg[k]-20*np.log10(z.std()); X+=[a/24+.7,b/24-.7]; Y+=[q,q]
M*=10**(np.interp(t,X,Y)/20); e=np.sqrt(fftconvolve(M.mean(0)**2,np.hanning(int(.3*SR))/np.hanning(int(.3*SR)).sum(),'same').clip(1e-12)); M*=np.minimum(1,(10**(-15/20)/np.maximum(e,1e-9)))**.5
print('最大',np.abs(M).max()); M=np.where(np.abs(M)>.75,np.sign(M)*(.75+.2*np.tanh((np.abs(M)-.75)/.2)),M); np.save('m/bgm.npy',M.astype(np.float32))
w=wave.open('bgm.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M.T*32767).astype('<i2').tobytes()); w.close()
db=lambda x:round(20*np.log10(x.std()+1e-9),1); print([(k,db(M[:,int(a*SR/24):int(b*SR/24)])) for k,(a,b) in CUT.items()])
