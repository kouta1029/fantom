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
 dict(id='T-1',v=P3+'N-1',sh=[J(0,z,470,520,1.,1.10,.6,.3),J(1.62,a1,625,700,1.,1.06,.45,.5),J(3.70,z,585,640,1.12,1.28,.35,.45)],tl=[T(.06,1.60,'高さ 48m',132,640,470,W_,2),T(3.72,None,'木の神殿',104,820,250,W_,1)]),
 dict(id='T-2',v=P3+'N-2',sh=[J(0,z,150,300,1.,1.12,.5,.4),J(2.30,z,396,440,1.05,1.12)],tl=[T(.05,2.28,'およそ 1000年前',92,640,520,W_,1)]),
 dict(id='T-3',v=P5+'T-3',tail=6,sh=[G(0,'fade',0,1,1.,1.)],tl=[T(1.10,None,'誰も 見ていない',96,820,100,'N',1)]),
 dict(id='T-4',v=P5+'T-4',sh=[J(0,a1,1000,1072,1.05,1.5,.42,.74)],tl=[T(.62,None,'足元',130,1010,560,W_,1)]),
 dict(id='T-5',v=P5+'T-5',sh=[G(0,'cloud',0,1,1.2,1.32)],tl=[T(2.1,None,'謎',190,1040,520,W_,2)]),
 dict(id='T-6',v=P5+'T-6',sh=[J(0,a2,60,86,1.,1.06,.5,.5),J(.85,a2,188,233,1.,1.06,.5,.5)],tl=[T(.05,.83,'2000年',132,640,430,W_,2),T(2.05,None,'？',220,300,210,W_,1)]),
 dict(id='T-7',v=P5+'T-7',sh=[G(0,'map',0,1)],tl=[T(.75,None,'謎の図',120,960,560,'X',1)]),
 dict(id='T-8',v=P5+'T-8',sh=[G(0,'blot',0,1)],tl=[T(1.12,None,'ありえない 長さ',78,955,360,'X',2)]),
 dict(id='T-9',v=P5+'T-9',sh=[G(0,'far',0,1)],tl=[T(1.15,None,'どこまで？',116,640,210,W_,1)]),
 dict(id='T-10',v=P5+'T-10',tail=3,sh=[G(0,'raise',0,1)],tl=[T(1.36,None,'どうやって？',110,850,140,W_,1)]),
 dict(id='T-11',v=P5+'T-11',tail=3,sh=[G(0,'sea',0,1)],tl=[T(1.22,None,'どこから？',116,640,180,W_,1)]),
 dict(id='T-12',v=P5+'T-12',tail=6,sh=[G(0,'moon',0,1),G(1.62,'dust',0,1)],tl=[T(2.12,None,'風も ないのに',96,880,100,W_,0)]),
 dict(id='T-13',v=P5+'T-13',tail=9,sh=[G(0,'pole',0,1)],tl=[T(1.5,None,'なぜ？',150,1000,300,W_,2)]),
 dict(id='T-14',v=P5+'T-14',tail=3,sh=[G(0,'three3',0,1)],tl=[]),
 dict(id='T-15',v=P5+'T-15',tail=3,sh=[G(0,'five',0,1)],tl=[]),
 dict(id='T-16',v=P5+'T-16',tail=16,sh=[G(0,'back',0,1),J(1.95,z,868,934,1.,1.05,.6,.4)],tl=[]),
 dict(id='T-17',v=P5+'T-17',tail=14,sh=[G(0,'seven',0,1)],tl=[]),
]
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.; sr=w.getframerate()
    if sr!=48000: a=np.interp(np.arange(int(len(a)*48000/sr))*sr/48000,np.arange(len(a)),a)
    return a
def tight(l,keep=.15):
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
    tp=1.07 if '/iz3/' not in l['v'] and '/iz5/' not in l['v'] else 1.0; m=np.cumsum(keepm)/48000/tp; o=a[keepm].copy(); b=np.where(np.diff(np.r_[0,np.flatnonzero(keepm)])>1)[0]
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
