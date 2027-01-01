"""冒頭〜3章の編集表。 声の無音をつめ、カットの始まりを曲の拍(0.5秒の半分)にそろえる
場面の時刻は「もとの声の秒数」で書き、つめたあとの秒数へ自動で直す"""
import wave,subprocess,os,json,numpy as np
FPS=24; Q=6      # カットの頭をそろえる単位(コマ)
P1,P2,P3='/root/iz1/v/','/root/iz2/v/','/root/iz3/v/'
z,a1,a2='/root/iz/f/','/root/iz1/f/','/root/iz2/f/'
# 場面: (声の秒, 種類, 始めコマ, 終わりコマ, 寄りの始め, 寄りの終わり, 中心x, 中心y)
def J(t,d,a,b,z0=1.,z1=1.05,cx=.5,cy=.5): return dict(t=t,k='J',d=d,a=a,b=b,z=(z0,z1),c=(cx,cy))
def R(t,s,a,b,z0=1.,z1=1.): return dict(t=t,k='R',d=s,a=a,b=b,z=(z0,z1),c=(.5,.5))
def G(t,f,a=0.,b=1.,z0=1.,z1=1.): return dict(t=t,k='G',d=f,a=a,b=b,z=(z0,z1),c=(.5,.5))
# 大きな文字: (出る声の秒, 消える声の秒(Noneは場面の終わり), 文字, 大きさ, x, y, 色, 効果音)
W_,R_,I_='W','R','I'
def T(t,e,s,sz,x,y,c=W_,h=0): return dict(t=t,e=e,s=s,sz=sz,x=x,y=y,c=c,h=h)
P5='/root/iz5/v/'
L=[
 dict(id='2-1',v=P5+'2-1',pre=.7,tail=8,sh=[R(0,'P',0,137)],tl=[T(1.5,None,'発掘調査',84,985,120,W_,1)]),
 dict(id='2-2',v=P5+'2-2',pre=.25,tail=6,sh=[R(0,'D',0,215)],tl=[T(5.45,None,'この下に、何かある',84,640,585,W_,1)]),
 dict(id='2-3',v=P5+'2-3',pre=.25,tail=8,sh=[R(0,'M',0,181)],tl=[T(2.38,4.3,'4世紀ごろ',92,300,140,W_,1)]),
 dict(id='2-4',v=P2+'2-2',pre=.35,tail=10,sh=[J(0,a2,196,343,1.,1.03,.45,.6)],tl=[T(2.36,None,'巨大な杉',104,400,200,W_,1)]),
 dict(id='2-5',v=P2+'2-3',pre=.25,tail=8,sh=[J(0,a2,351,440,1.,1.03),J(3.18,a2,445,524,1.18,1.3,.68,.4)],tl=[T(.35,1.98,'17日後',116,860,470,W_,1),T(3.3,None,'2本目',116,400,560,W_,1)]),
 dict(id='2-6',v=P2+'2-4',seg=(0,3.0),pre=.2,sh=[J(0,a2,546,634,1.,1.)],tl=[]),
 dict(id='間',dur=1.5,sh=[J(0,a2,634,672,1.,1.)],tl=[]),
 dict(id='2-7',v=P2+'2-4',seg=(3.22,6.84),pre=.05,tail=12,sh=[J(0,a2,690,722,1.10,1.04),J(4.9,a2,722,812,1.18,1.26,.55,.12)],tl=[T(3.24,4.7,'3本で',150,640,440,W_,2),T(4.96,None,'1本',190,640,420,R_,2)]),
 dict(id='2-8',v=P2+'2-5',pre=.25,tail=12,sh=[J(0,a2,830,1022,1.,1.)],tl=[]),
 dict(id='2-9',v=P2+'2-6',pre=.25,tail=10,sh=[J(0,a2,1032,1196,1.,1.04,.5,.6)],tl=[T(3.1,None,'届かない',104,640,585,W_,1)]),
 dict(id='2-10',v=P2+'2-7',pre=.25,tail=10,sh=[J(0,a2,1206,1412,1.,1.)],tl=[T(4.62,None,'3倍以上',116,330,150,R_,2)]),
 dict(id='2-11',v=P5+'2-11',pre=.25,tail=10,sh=[G(0,'hole',0,1)],tl=[]),
 dict(id='2-12',v=P5+'2-12',pre=.2,tail=8,sh=[R(0,'S',0,139)],tl=[T(3.75,None,'びくとも、しない',84,640,590,W_,1)]),
 dict(id='2-13',v=P5+'2-13',pre=.25,tail=10,sh=[R(0,'N',0,95),R(2.72,'B',0,95)],tl=[T(.55,2.6,'40cm超え',104,640,150,W_,1)]),
 dict(id='2-14',v=P2+'2-8',pre=.25,tail=10,sh=[J(0,a2,1424,1482,1.,1.),J(1.9,a2,1482,1615,1.,1.)],tl=[T(.35,1.85,'全部で 3か所',96,640,560,W_,1)]),
 dict(id='2-15',v=P5+'2-15',pre=.3,tail=8,sh=[J(0,a2,1626,1704,1.15,1.35,.35,.4)],tl=[T(1.1,None,'なぜ、腐らない？',88,640,590,W_,1)]),
 dict(id='2-16',v=P5+'2-16',pre=.2,tail=10,sh=[G(0,'river',0,1),J(3.3,a2,1690,1761,1.,1.06)],tl=[T(4.2,None,'地下水が、守った',92,640,590,W_,1)]),
 dict(id='2-17',v=P5+'2-17',pre=.3,tail=8,sh=[R(0,'W',0,103)],tl=[]),
 dict(id='2-18',v=P5+'2-18',pre=.3,tail=8,sh=[G(0,'carbon',0,1)],tl=[]),
 dict(id='2-19',v=P5+'2-19',pre=.2,tail=12,sh=[G(0,'clock',0,1)],tl=[]),
 dict(id='2-20',v=P2+'2-10',pre=.3,tail=10,sh=[J(0,a2,1782,2000,1.,1.0)],tl=[]),
 dict(id='2-21',v=P2+'2-11',pre=.35,tail=14,sh=[J(0,a2,2034,2196,1.,1.05)],tl=[]),
 dict(id='2-22',v=P5+'2-22',pre=.3,tail=24,sh=[G(0,'fill',0,1)],tl=[]),
]
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.; sr=w.getframerate()
    if sr!=48000: a=np.interp(np.arange(int(len(a)*48000/sr))*sr/48000,np.arange(len(a)),a)
    return a
def tight(l,keep=.30):
    """声の無音をつめ、章の声は少しだけ速くする。 -> 波形, もとの秒→新しい秒"""
    a=rd(l['v']+'.wav'); s,e=l.get('seg',(0,len(a)/48000)); a=a[int(s*48000):int(e*48000)]; h=480; n=len(a)//h; q=np.abs(a[:n*h]).reshape(n,h).max(1)<.010; keepm=np.ones(len(a),bool); i=0
    while i<n:
        if q[i]:
            j=i
            while j<n and q[j]: j+=1
            d=(j-i)*.01; k=keep if i>0 and j<n else .03
            if d>k+.02:
                c=int((i*.01+k*.62)*48000); keepm[c:c+int((d-k)*48000)]=False
            i=j
        else: i+=1
    tp=1.03 if '/iz2/' in l['v'] else 1.0; m=np.cumsum(keepm)/48000/tp; o=a[keepm].copy(); b=np.where(np.diff(np.r_[0,np.flatnonzero(keepm)])>1)[0]
    for x in b: r=min(120,x,len(o)-x); r>0 and (o.__setitem__(slice(x-r,x),o[x-r:x]*np.linspace(1,0,r)),o.__setitem__(slice(x,x+r),o[x:x+r]*np.linspace(0,1,r)))
    if tp!=1: o=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'atempo={tp}','-f','f32le','-'],input=o.astype(np.float32).tobytes(),capture_output=True).stdout,np.float32).astype(float)
    return o,(lambda t:float(np.interp(t-s,np.arange(len(m))/48000,m)))
f=0; VOX=[]
for l in L:
    l['f0']=f; pre=l.get('pre',.08)
    if 'v' in l: o,mp=tight(l); n=(pre+len(o)/48000+.10)*FPS+l.get('tail',0); VOX.append((f/FPS+pre,o)); g=lambda t:pre+mp(t)
    else: n=l['dur']*FPS; g=lambda t:t
    n=int(np.ceil(n/Q-.15)*Q); l['n']=n; f+=n; S=l['sh']
    for i,s in enumerate(S): s['f0']=0 if i==0 else int(round(g(s['t'])*FPS))
    for i,s in enumerate(S): s['f1']=S[i+1]['f0'] if i+1<len(S) else n
    for t in l['tl']: t['f0']=max(0,int(round(g(t['t'])*FPS))-1); t['f1']=n if t['e'] is None else int(round(g(t['e'])*FPS))
END=f
def at(n): return next(l for l in L if l['f0']<=n<l['f0']+l['n'])
if __name__=='__main__':
    print(END,END/24,'場面',sum(len(l['sh']) for l in L)); [print(l['id'],round(l['f0']/24,2),round(l['n']/24,2),[round((s['f1']-s['f0'])/24,1) for s in l['sh']]) for l in L]
