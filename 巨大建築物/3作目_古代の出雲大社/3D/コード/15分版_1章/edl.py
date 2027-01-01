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
P5='/root/iz5/v/'; P6='/root/iz6/v/'
L=[
 dict(id='1-1',v=P1+'1-1',pre=1.2,tail=16,sh=[J(0,a1,4,91,1.,1.0),J(2.30,a1,96,195,1.,1.0)],tl=[],fadein=1),
 dict(id='1-2',v=P1+'1-2',pre=.3,tail=10,sh=[J(0,a1,206,372,1.,1.0)],tl=[T(2.6,None,'いま 24m',92,300,150,W_,1)]),
 dict(id='1-3',v=P6+'1-3',pre=.2,tail=8,sh=[R(0,'H',0,89)],tl=[]),
 dict(id='1-4',v=P6+'1-4',pre=.2,tail=10,sh=[R(0,'H',90,203)],tl=[T(1.25,None,'なぜ、出雲に？',92,640,150,W_,1)]),
 dict(id='1-5',v=P6+'1-5',pre=.7,tail=8,sh=[G(0,'sumi',0,1)],tl=[]),
 dict(id='1-6',v=P6+'1-6',pre=.15,tail=12,sh=[G(0,'sumi2',0,1)],tl=[]),
 dict(id='1-7',v=P6+'1-7',pre=.3,tail=8,sh=[G(0,'back',0,1),J(4.2,a1,1455,1500,1.,1.08)],tl=[]),
 dict(id='1-8',v=P1+'1-3',pre=.3,tail=12,sh=[J(0,a1,396,560,1.0,1.0)],tl=[T(2.42,None,'2倍の 48m',88,985,88,R_,2)]),
 dict(id='1-9',v=P6+'1-9',pre=.3,tail=14,sh=[G(0,'three96',0,1)],tl=[]),
 dict(id='1-10',v=P1+'1-5',pre=.3,tail=10,sh=[J(0,a1,775,915,1.,1.0)],tl=[]),
 dict(id='1-11',v=P6+'1-11',pre=.3,tail=8,sh=[J(0,a1,972,1084,1.,1.0)],tl=[]),
 dict(id='1-12',v=P6+'1-12',pre=.35,tail=46,sh=[J(0,a1,1318,1437,1.,1.0),J(1.9,a1,1446,1446+52,1.,1.0)],tl=[]),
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
    tp=1.03 if '/iz1/' in l['v'] else 1.0; m=np.cumsum(keepm)/48000/tp; o=a[keepm].copy(); b=np.where(np.diff(np.r_[0,np.flatnonzero(keepm)])>1)[0]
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
