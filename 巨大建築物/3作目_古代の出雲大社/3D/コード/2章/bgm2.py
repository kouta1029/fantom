"""2章のBGM。楽譜をコードで書き、録音をもとにした楽器の音(FluidR3 / MuseScore General、MITライセンス)で鳴らす。 -> bgm.wav"""
import numpy as np,struct,subprocess,os,wave
from scipy.signal import fftconvolve,butter,sosfiltfilt
from plan import *
SR=48000; TT=END/24; L=int(TT*SR); t=np.arange(L)/SR; os.makedirs('m',exist_ok=True); rng=np.random.default_rng(22)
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
c1,c2,c3,c4,c5,c6,c7,c8,c9,cA,cB=[c(f'2-{i}') for i in range(1,12)]; H0,H1=c4+4.45,c4+6.40      # 2-4: 3本が見えた瞬間に全部の音を切る
def kot(a,step,seq,v=62,gain=0):
    for i,x in enumerate(seq.split()):
        if x!='.': ko.n(a+i*step,1.8,x.replace('+',' '),v+(6 if i%4==0 else 0)+gain*i/12)
sh.sw((0,90),(c9,90),(TT,90)); ce.sw((0,100),(TT,104)); ba.sw((0,90),(TT,100))
def sha(a,seq):
    for x,d,v in seq: sh.bend(a-.02,a+.16,-.45,0); sh.n(a,d+.05,x,v,0); d>.8 and sh.vib(a+.45,a+d,.14); a+=d
def cel(a,seq):
    for x,d,v in seq: ce.n(a,d+.07,x,v,0); d>.9 and ce.vib(a+.3,a+d,.09,5.3); a+=d
def pad(a,b,lo,hi,v=62): vb.n(a,b-a+.12,lo,v,0); va.n(a,b-a+.12,hi,v-8,0)
# --- 2000年の春。穴の底 ---
vb.sw((0,20),(2,62),(c2,58)); va.sw((0,10),(3,46),(c2,50)); vb.n(.05,c2,'D2 A2',62,0); va.n(1.4,c2-1.3,'A4 E5',42,0); ba.n(.1,3.6,'D1',56); ba.n(3.9,3.6,'D1',50)
sha(.75,(('D5',.5,62),('E5',.35,60),('A4',1.5,68))); kot(2.7,.52,'D4 . A4 . E4 . . D5 . A4',50); [ha.n(a,3,x,40) for a,x in((.1,'D3'),(3.9,'A2'))]
# --- 刷毛。同じ間で払いつづける ---
b=.46; vb.sw((c2+.02,56),(c3-.3,84),(c3,70)); va.sw((c2+.02,44),(c3-.3,76),(c3,60)); pad(c2,c2+3.7,'D2 A2','F4 A4',58); pad(c2+3.7,c3,'G2 D3','G4 Bb4 D5',64); kot(c2+.10,b,'D4 F4 A4 . D4 F4 C5 . G4 Bb4 D5 . G4 D5 F5',52,12); [pz.n(c2+.1+i*b*2,.35,'D2' if i<4 else 'G2',50+i*2) for i in range(7)]
cel(c2+3.2,(('A3',.5,60),('D4',.5,64),('F4',1.6,72),('E4',.85,66)))
# --- 夕方。2本目 ---
vb.sw((c3,66),(c3+3.,76),(c3+4.2,104),(c4-.4,70),(c4,50)); va.sw((c3,56),(c3+3.,70),(c3+4.2,104),(c4-.4,64),(c4,40)); pad(c3,c3+1.9,'Bb1 F2','D4 F4 A4',66); pad(c3+1.9,c3+3.9,'G2 D3','D4 G4 Bb4',68); pad(c3+3.9,c4,'F2 C3','C4 F4 A4 C5',80); hr.sw((c3+3.,30),(c3+4.2,84),(c4-.2,30)); hr.n(c3+3.9,c4-c3-4.,'F3 C4',62,0)
cel(c3+.15,(('D4',1.,72),('C4',.45,66),('Bb3',1.2,72),('A3',.5,64),('Bb3',.65,68),('C4',2.6,80))); [ha.n(c3+3.9+i*.1,2.4,x,50+i*2) for i,x in enumerate('F3 C4 F4 A4 C5 F5'.split())]; sha(c3+5.0,(('A4',.35,58),('C5',1.4,64)))
# --- 3本。ふくらんで、切れる ---
tr.sw((c4,16),(c4+2.,54),(H0-.05,127)); tr.n(c4,2.3,'A3 D4',62,0); tr.n(c4+2.2,H0-c4-2.2,'A3 D4 E4 A4',84,0); vb.sw((c4+.02,44),(c4+2,66),(H0-.05,122),(H1-.3,20),(H1,96),(H1+1.2,80),(c4+8.6,60),(c5-.5,70),(c5,44)); vb.n(c4,2.4,'D2 A2',62,0); vb.n(c4+2.3,H0-c4-2.3,'Bb1 F2',84,0)
k=0; a=c4+.4; st=.6
while a<H0-.15: ta.n(a,.8,'C3',38+k*4); ko.n(a,.9,'A4' if k%2 else 'D4',46+k*3); a+=st; st=max(.16,st*.9); k+=1
ta.n(H0-.03,2,'A2',100,0)
ta.n(H1+.03,3.5,'E2',104,0); ti.n(H1+.03,3,'D2',74,0); ba.n(H1+.03,3.6,'D1',96,0); vb.n(H1+.03,3.4,'D1 D2',74,0)      # 低い音を1つ
va.sw((c4,10),(c4+8.6,24),(c5-.8,66),(c5,40)); pad(c4+8.7,c5,'D2 A2','F#4 A4 D5',56); hr.n(c4+9.6,2.2,'D3 A3',46,0)
# --- 図解。数える ---
def count(a0,a1,roots,seq,n):
    b=(a1-a0-.1)/n
    for i in range(n):
        r=roots.split()[i*len(roots.split())//n]; pz.n(a0+.05+i*b,.35,f'{r}{2 if i%4==0 else 3}',58 if i%4==0 else 44)
        if i%4 in(1,3): pz.n(a0+.05+i*b+b/2,.3,{'D':'A4','G':'D5','Bb':'F4','A':'E4'}[r],38)
    kot(a0+.05+b/2,b,seq,46)
vb.sw((c5+.05,26),(c5+4.6,40),(c5+6.,78),(c6,64)); va.sw((c5+.05,18),(c5+4.6,40),(c5+6.,80),(c6,60)); count(c5,c6,'D G Bb A','D5 . A4 F4 . Bb4 . D5 F5 . D5 Bb4 . E5 C#5 .',17); va.n(c5+4.4,c6-c5-4.3,'D4 F4 A4',52,0); [ta.n(c5+a_,1,'C3',v_) for a_,v_ in((2.75,50),(4.95,56),(5.95,72))]
# --- 横に立つ ---
vb.sw((c6,62),(c6+3.,88),(c6+4.3,112),(c7-.4,66),(c7,30)); va.sw((c6,54),(c6+3.,84),(c6+4.3,112),(c7-.4,60),(c7,24)); pad(c6,c6+2.,'Bb1 F2','D4 F4 Bb4',68); pad(c6+2.,c6+3.9,'C2 G2','E4 G4 C5',74); pad(c6+3.9,c7,'D2 A2','F#4 A4 D5',84); hr.sw((c6,40),(c6+4.2,92),(c7,24)); hr.n(c6+2.,1.9,'G3 C4',56,0); hr.n(c6+3.9,c7-c6-4.,'A3 D4',66,0); ta.n(c6+3.9,2,'A2',74); [ha.n(c6+3.9+i*.07,2.6,x,54) for i,x in enumerate('D3 A3 D4 F#4 A4 D5'.split())]; cel(c6+.2,(('F4',.9,72),('D4',.9,68),('E4',.9,72),('G4',1.,76),('F#4',2.4,82)))
# --- 87cm と 3m ---
count(c7,c8,'D Bb G A','A4 . D5 . F5 . D5 . G4 Bb4 . D5 . C#5 . E5 .',18); vb.sw((c7+.05,24),(c7+5.,50),(c7+6.4,82),(c8,70)); va.sw((c7+.05,20),(c7+5,50),(c7+6.4,84),(c8,66)); va.n(c7+2.,3.,'D4 F4',44,0); va.n(c7+4.9,c8-c7-4.8,'C#4 E4 A4',58,0); vb.n(c7+4.9,c8-c7-4.8,'A2 E3',60,0); [ta.n(c7+5.4+j*.42,1.,'C3',62+j*12) for j in range(3)]
# --- 上へ引く。1つずつ見つかる ---
h=[c8+2.55,c8+3.55,c8+5.]; vb.sw((c8,66),(c8+2.5,96),(h[2],122),(c9-.8,84),(c9,20)); va.sw((c8,58),(c8+2.5,92),(h[2],122),(c9-.8,76),(c9,16)); ch.sw((c8+1,20),(h[2],112),(c9-.6,60),(c9,10))
for a,b,lo,hi,v in((c8,h[0],'D2 A2','F4 A4 D5',74),(h[0],h[1],'F2 C3','F4 A4 C5',82),(h[1],h[2],'G2 D3','G4 Bb4 D5',88),(h[2],c9,'D2 A2 D3','F#4 A4 D5 F#5',96)): pad(a,b,lo,hi,v)
hr.sw((c8,40),(h[2],108),(c9-.6,50),(c9,10)); hr.n(h[0],1.,'F3 C4',62,0); hr.n(h[1],1.45,'G3 D4',70,0); hr.n(h[2],c9-h[2],'A3 D4',82,0); ch.n(h[0],h[2]-h[0],'F4 C5',50,0); ch.n(h[2],c9-h[2],'A4 D5',74,0)
for i,a in enumerate(h): ta.n(a,2.2,'A2',80+i*12); ti.n(a,2,('F2','G2','D2')[i],62+i*10); [ha.n(a+j*.05,2.,x,58) for j,x in enumerate((('F3','A3','C4','F4'),('G3','Bb3','D4','G4'),('D3','A3','D4','F#4','A4','D5'))[i])]
kot(c8+.1,.31,'D4 A4 D5 F5 A4 D5 F5 .',52,10)
# --- 地下の水 ---
va.sw((c9,16),(c9+2.5,56),(cA-.3,44),(cA,24)); vb.sw((c9+.02,20),(c9+2.5,50),(cA,30)); va.n(c9+.1,3.1,'A4 D5 E5',44,0); va.n(c9+3.1,cA-c9-3.,'G4 C5 E5',44,0); vb.n(c9+.1,3.1,'D2 A2',50,0); vb.n(c9+3.1,cA-c9-3.,'C2 G2',50,0); ha.sw((0,127),(TT,127)); [ha.n(c9+.15+i*.36,2.2,x,44+(i%3)*4) for i,x in enumerate('D4 A4 E5 D5 A4 F5 E5 D5 C4 G4 E5 D5 G4 C5 E5'.split()) if x]
# --- 年をさかのぼる ---
a=cA+1.1; e=cA+4.7; n_=24; sc='D6 C6 A5 G5 F5 D5 C5 A4 G4 F4 D4 C4 A3 G3 F3 D3'.split()
for i in range(n_):      # まんなかで速く、終わりで遅くなる
    x_=(i+.5)/n_; y_=np.arcsin(2*x_-1)/np.pi+.5; ko.n(a+(e-a)*y_,.9,sc[min(15,i*16//n_)],50+i*.6); i%3==0 and pz.n(a+(e-a)*y_,.3,sc[min(15,i*16//n_)].replace('6','4').replace('5','3'),50)
kot(cA+.15,.42,'D5 . E5',46); vb.sw((cA+.02,34),(cA+2.8,76),(e,104),(e+1.2,80),(cB-.8,60),(cB,10)); va.sw((cA+.02,26),(cA+2.8,66),(e,100),(e+1.2,76),(cB-.8,56),(cB,8)); pad(cA+.1,cA+2.6,'D2 A2','F4 A4',56); pad(cA+2.6,e,'C2 G2','E4 G4 C5',68); pad(e,cA+7.4,'G2 D3','G4 Bb4 D5',80); pad(cA+7.4,cB,'D2 A2','F4 A4 D5',64); ta.n(e,2.2,'A2',84); ti.n(e,2,'G2',66); hr.sw((e-.2,70),(e+2.6,40)); hr.n(e,2.6,'D3 G3',58,0); sha(cA+7.6,(('A4',.4,58),('D5',1.3,64)))
# --- 柱が、地面まで伸びる ---
u0,u1=cB+1.,cB+4.5; w=(u1-u0)/3; vb.sw((cB+.02,24),(u0,66),(u1,124),(u1+.5,104),(u1+2.,50),(TT,0)); va.sw((cB+.02,20),(u0,56),(u1,124),(u1+.5,100),(u1+2.,44),(TT,0)); ch.sw((u0,30),(u1,118),(u1+.6,92),(u1+2.,36),(TT,0)); hr.sw((u0,50),(u1,116),(u1+.6,90),(u1+1.8,30),(TT,0)); vb.n(cB,1.05,'D2 A2',60,0)
for i,(lo,hi) in enumerate((('Bb1 F2','D4 F4 Bb4'),('C2 G2','E4 G4 C5'),('C2 G2','E4 G4 C5 E5'))): a=u0+i*w; pad(a,a+w,lo,hi,78+i*8); [(ce.n(a+j*w/4,w/4*.75,lo.split()[0].replace('1','2') if i==0 else 'C3',62+i*9)) for j in range(4)]; ta.n(a,1.5,'A2' if i==0 else 'C3',74+i*8)
for j in range(4): ta.n(u1-.6+j*.15,.5,'C3',58+j*12)
ch.n(u0+w,2*w,'G4 C5',58,0); hr.n(u0+w,2*w,'G3 C4',70,0); D_=2.1; pad(u1,u1+D_,'D2 A2 D3','F#4 A4 D5 F#5',100); ch.n(u1,D_,'A4 D5',84,0); hr.n(u1,D_,'D3 A3 D4',86,0); ba.n(u1,D_,'D1 D2',92,0); ti.n(u1,2,'D2',94,0); ta.n(u1,2.4,'A2',108,0); ta.n(u1+.02,2.4,'E2',96,0)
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
tg={'2-1':-27,'2-2':-26,'2-3':-24,'2-4':-24,'2-5':-26.5,'2-6':-23,'2-7':-26.5,'2-8':-22,'2-9':-26,'2-10':-25,'2-11':-21}; X=[];Y=[]
for k,(a,b) in CUT.items(): z=M[:,int(a*SR/24):int(b*SR/24)]; q=tg[k]-20*np.log10(z.std()); X+=[a/24+.7,b/24-.7]; Y+=[q,q]
M*=10**(np.interp(t,X,Y)/20); e=np.sqrt(fftconvolve(M.mean(0)**2,np.hanning(int(.3*SR))/np.hanning(int(.3*SR)).sum(),'same').clip(1e-12)); M*=np.minimum(1,(10**(-15/20)/np.maximum(e,1e-9)))**.5
g_=1-(t>H0)*(t<H1)*1.; k_=int(.10*SR); g_=np.convolve(g_,np.hanning(k_)/np.hanning(k_).sum(),'same'); M*=g_; print('最大',np.abs(M).max()); M=np.where(np.abs(M)>.75,np.sign(M)*(.75+.2*np.tanh((np.abs(M)-.75)/.2)),M); np.save('m/bgm.npy',M.astype(np.float32))
w=wave.open('bgm.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M.T*32767).astype('<i2').tobytes()); w.close()
db=lambda x:round(20*np.log10(x.std()+1e-9),1); print([(k,db(M[:,int(a*SR/24):int(b*SR/24)])) for k,(a,b) in CUT.items()])
