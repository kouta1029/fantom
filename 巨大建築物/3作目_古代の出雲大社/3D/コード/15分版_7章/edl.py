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
P7='/root/iz12/v/'
L=[
 dict(id='7-1',v=P7+'7-1',pre=.9,tail=10,sh=[G(0,'asa',0,1)],tl=[T(2.2,None,'確かなのは、柱だけ',84,640,130,'X',1)]),
 dict(id='7-2',v=P7+'7-2',pre=.25,tail=10,sh=[G(0,'nobi',0,1)],tl=[T(2.75,None,'5人の、復元案',110,640,150,'X',1)]),
 dict(id='7-3',v=P7+'7-3',pre=.25,tail=8,sh=[G(0,'hitori',0,1)],tl=[]),
 dict(id='7-4',v=P7+'7-4',pre=.2,tail=8,sh=[G(0,'sannin',0,1)],tl=[]),
 dict(id='7-5',v=P7+'7-5',pre=.2,tail=12,sh=[G(0,'gonin',0,1)],tl=[]),
 dict(id='7-6',v=P7+'7-6',pre=.25,tail=12,sh=[G(0,'saka',0,1)],tl=[]),
 dict(id='7-7',v=P7+'7-7',pre=.25,tail=14,sh=[G(0,'narabi',0,1)],tl=[]),
 dict(id='7-8',v=P7+'7-8',pre=.25,tail=12,sh=[G(0,'futo',0,1)],tl=[]),
 dict(id='7-9',v=P7+'7-9',pre=.25,tail=12,sh=[G(0,'keidai',0,1)],tl=[]),
 dict(id='7-10',v=P7+'7-10',pre=.3,tail=12,sh=[G(0,'kaji',0,1)],tl=[]),
 dict(id='7-11',v=P7+'7-11',pre=.25,tail=10,sh=[G(0,'ishi',0,1)],tl=[]),
 dict(id='7-12',v=P7+'7-12',pre=.25,tail=14,sh=[G(0,'modori',0,1),J(4.3,a1,330,392,1.26,1.32,.565,.44)],tl=[T(4.35,None,'1744年 いまの本殿',92,640,560,'X',1)]),
 dict(id='7-13',v=P7+'7-13',pre=.5,tail=18,sh=[G(0,'nazo',0,1)],tl=[]),
 dict(id='7-14',v=P7+'7-14',pre=.3,tail=22,sh=[G(0,'hari',0,1)],tl=[]),
 dict(id='7-15',v=P7+'7-15',pre=.35,tail=20,sh=[G(0,'nokoru',0,1)],tl=[T(5.1,None,'ここに、いた',120,640,130,'X',1)]),
 dict(id='7-16',v=P7+'7-16',pre=.4,tail=16,sh=[G(0,'shita',0,1)],tl=[]),
 dict(id='7-17',v=P7+'7-17',pre=.5,tail=26,sh=[G(0,'ashi',0,1)],tl=[]),
 dict(id='7-18',dur=9.0,sh=[J(0,a1,788,985,1.20,1.12,.60,.44)],tl=[]),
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
    tp=1.03 if '/iz2/' in l['v'] or '/iz1/' in l['v'] else 1.0; m=np.cumsum(keepm)/48000/tp; o=a[keepm].copy(); b=np.where(np.diff(np.r_[0,np.flatnonzero(keepm)])>1)[0]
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
