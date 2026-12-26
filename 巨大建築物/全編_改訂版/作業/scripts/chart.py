from lib import *
def word(im,s,y=540,sz=170,col=FG,a=1,**k):text(im,s,960,y,sz,col,a,w=k.get('w',900))
def num(im,s,u,x,y,sz=260,col=AC,a=1,anc='m'):
    w=tw(s,sz,900);w2=tw(u,sz*.42,700)+18 if u else 0;x0={'m':x-(w+w2)/2,'l':x,'r':x-w-w2}[anc]
    text(im,s,x0,y,sz,col,a,'l',w=900);text(im,u,x0+w+18,y+sz*.24,sz*.42,FG,a,'l',w=700);return x0,w+w2
# ───── 1章
def gap97(t,e,D):
    im=dark();b=e(2)-.1;k=1-ss(b,b+.4,t)
    if k>0:
        n=out(-.1,.5,t);num(im,'9.7','倍',960,540,int(430),AC,k*ss(0,.15,t))
        text(im,'必要とされる性能との差',960,250,48,MU,k*ap(t,.2),w=600)
    if t>b:
        a=ap(t,b+.2);X=300;U=1340/72.634
        text(im,'必要とされる糸',X,300,54,FG,a,'l',w=700);rect(im,(X,350,X+1340*out(b+.3,b+1.3,t),450),(122,142,160),a,6)
        c=ap(t,e(3)-.2);text(im,'いまの最新の糸（2026年）',X,560,54,FG,c,'l',w=700);w=7.5*U*out(e(3),e(3)+.6,t);rect(im,(X,610,X+w,710),AC,c,6)
        d=ap(t,e(4)-.1);seg(im,(X+w+18,660),(X+1340,660),AC,d,3,out(e(4),e(4)+.9,t),20);seg(im,(X+1340,460),(X+1340,720),LN,d,2,1,14);text(im,'約9.7倍の差',X+780,790,84,AC,d,w=900)
        text(im,'重さ当たりの強さ（比強度）の比較｜第三者試算・安全率1.5を含む',X,960,36,MU,a,'l',w=500)
    return im
def year(t,e,D,s='2050',l='',q=0):
    im=grad((10,14,21),(20,29,40)).copy()
    if q:
        a=ss(0,.6,t);b=ap(t,e(3)-.1,.6);x=mix(960,880,b);text(im,s,x,540,430,FG,a,w=900);text(im,'？',x+tw(s,430,900)/2+160,540,400,AC,b,w=800)
    else:
        text(im,s,960,560,460,FG,ss(0,.2,t),w=900);text(im,l,960,250,60,AC,ap(t,.25),w=700);text(im,'公式構想値（2012年）',960,880,38,MU,ap(t,.4),w=500)
    return im
def _plan(im,t,l1,l2,l3,p1,p2):
    X=(330,960,1590);Y=620
    for k,p in((0,p1),(1,p2)):
        a,b=X[k]+24,X[k+1]-30;seg(im,(a,Y),(b,Y),(92,104,126),.18,3,1,18);arrow(im,(a,Y),(b,Y),INK,1,4,p)
    for x,a,s1,s2,s3 in((X[0],l1,'構想を公表','2012','年'),(X[1],l2,'着工','2025','年'),(X[2],l3,'静止軌道の駅を開く','2050','年')):
        w=text(im,s2,x-30,470,128,INK,a,w=900);text(im,s3,x-30+w/2+12,496,58,INK,a,'l',w=700);text(im,s1,x,350,46,(92,104,126),a,w=700)
        circ(im,x,Y,15,INK,max(.15,a),0 if a>.5 else 3)
    return X,Y
def plan(t,e,D):
    im=paper();a2=ap(t,e(3)-.3);X,Y=_plan(im,t,ap(t,.2),a2,ap(t,e(5)-.3),out(e(1),e(3)-.2,t),out(e(4)-.2,e(5),t))
    text(im,'技術の課題を解いたうえで',645,Y+70,38,(92,104,126),ap(t,e(2)),w=600);text(im,'25年の工事',1275,Y+76,56,INK,ap(t,e(4)),w=800)
    text(im,'公式構想値（2012年）｜条件付きの想定',960,900,40,(92,104,126),1,w=500);return im
def passed(t,e,D):
    im=paper();X,Y=_plan(im,t,.35,1,.35,1,1);p=out(.25,.8,t);seg(im,(770,540),(1150,400),(190,48,38),1,11,p);text(im,'着工されないまま過ぎた',960,790,72,(176,44,36),ap(t,.7),w=900);return im
def quote(t,e,D):
    im=Image.new('RGB',(W,H),(38,51,63));text(im,'2025年12月の取材｜研究者の発言',960,330,48,(190,204,216),ss(0,.3,t),w=600);text(im,'「2050年以降の実用化」',960,560,146,(255,255,255),ap(t,.25),w=900);return im
def word1(t,e,D,a='',b=''):
    im=grad((18,24,32),(28,37,47)).copy();text(im,a,960,400,72,(190,204,216),ss(0,.3,t),w=700);text(im,b,960,600,180 if len(b)<7 else 150,FG,ap(t,min(.6,D*.3)),w=900);return im
def walls(t,e,D):
    im=dark();S=('材料','安全','制度','お金');T=[e(k) for k in range(4)]
    j=sum(t>=x-.06 for x in T)-1;tf=e(4)-.1
    if t<tf and j>=0:
        a=ss(T[j]-.06,T[j]+.12,t);word(im,S[j],540,340,FG,a);text(im,f'{j+1}',960,240,64,AC,a,w=800)
    elif t>=tf:
        for k,s in enumerate(S):
            x=330+k*420;a=ap(t,tf+k*.09);rect(im,(x-175,420,x+175,660),(30,42,55),a,10);rect(im,(x-175,420,x+175,660),LN,a,10,2);text(im,s,x,540,104,FG,a,w=900)
    return im
# ───── 2章
def _tw(im,h,col=INK,a=1,red=0,y0=880,x=960,wb=170,wt=26,n=26):
    m=int(n*h)
    for k in range(m):
        f0,f1=k/n,(k+1)/n;w0,w1=mix(wb,wt,f0**.7),mix(wb,wt,f1**.7);ya,yb=y0-700*f0,y0-700*f1;r=red*max(0,1-f0*2.6);c=tuple(mix(u,v,r) for u,v in zip(col,(196,44,32)))
        poly(im,[(x-w0,ya),(x-w1,yb),(x+w1,yb),(x+w0,ya)],c,a,2.6,True);seg(im,(x-w0,ya),(x+w1,yb),c,a*.6,1.5);seg(im,(x+w0,ya),(x-w1,yb),c,a*.6,1.5)
        if r>.05:poly(im,[(x-w0,ya),(x-w1,yb),(x+w1,yb),(x+w0,ya)],(196,44,32),a*r*.42,1,fill=True)
def tower(t,e,D,st=0):
    im=paper()
    if st==0:h=ss(0,D*.9,t);x=960
    else:h=1;x=mix(960,1330,ss(0,.9,t))
    seg(im,(220,882),(1700,882),INK,1,4);_tw(im,h,x=x)
    if st:
        text(im,'1895',430,430,230,INK,ap(t,.25),w=900);text(im,'年',735,476,80,INK,ap(t,.25),'l',w=700) if 0 else None
        text(im,'ツィオルコフスキー',430,600,58,INK,ap(t,e(1)),w=700);b=ap(t,e(3)-.2);text(im,'地上から積み上げる塔',430,690,44,(92,104,126),b,w=600)
        arrow(im,(x+260,860),(x+260,240),(92,104,126),b,5,out(e(2),e(3)+.8,t));text(im,'宇宙へ',x+260,200,40,(92,104,126),ap(t,e(3)+.5),w=600)
    return im
def crush(t,e,D):
    im=paper();seg(im,(220,882),(1700,882),INK,1,4);_tw(im,1,x=960,red=ss(e(1),e(2)+.8,t))
    for k in range(4):
        y=260+k*150;a=ap(t,e(1)+k*.2);arrow(im,(700-k*22,y),(700-k*22,y+90+k*18),(196,44,32),a,5+k*2,1,22+k*4)
    text(im,'自分の重さ',430,420,64,(176,44,36),ap(t,e(2)),w=800);text(im,'圧縮',1420,560,130,INK,ap(t,e(2)+.3),w=900);return im
def flip(t,e,D):
    im=paper();u=ss(e(1)-.4,e(1)+1.1,t);v=ss(e(1)+.6,e(3)+.4,t);A=im.copy();seg(A,(220,882),(1700,882),INK,1,4)
    if u<1:
        _tw(A,1,a=1-v,red=1-u);r=180*u;im=A.rotate(r,Image.BICUBIC,center=(960,540),fillcolor=(238,230,212)) if u>0 else A
    if u>=1:
        seg(im,(220,198),(1700,198),INK,1,4);k=1-ss(e(1)+1.1,e(3)+.2,t)
        if k>0:_tw(im,1,a=k*(.9),y0=198,n=26) if 0 else None
        _w=mix(170,5,1-k)
        poly(im,[(960-_w,198),(960+_w,198),(960+max(4,_w*.16),898),(960-max(4,_w*.16),898)],INK,1,1,fill=True)
        z=ss(e(1)+1.1,e(1)+1.7,t)
        if z<1:im=Image.blend(A.transpose(Image.ROTATE_180),im,z)
        a=ap(t,e(2)-.1);text(im,'圧縮',470,540,130,(150,152,160),a*(1-.45*ap(t,e(3))),w=900);arrow(im,(650,540),(840,540),INK,ap(t,e(3)-.2),7,1,30);b=ap(t,e(3)-.1);text(im,'張力',1330,540,170,(176,44,36),b,w=900);arrow(im,(1010,700),(1010,860),(176,44,36),b,7,1,28)
        text(im,'支えるのは、上から',1330,690,46,(92,104,126),ap(t,e(4)),w=600)
    return im
@functools.lru_cache(None)
def polar(d):
    w=1800;o=np.asarray(img(P+'polar.png').convert('L')).astype(np.float32)[...,None]/255;c=np.array([28,74,116])*(1-o)+np.array([112,140,124])*o;y,x=np.mgrid[-1:1:w*1j,-1:1:w*1j];r=np.sqrt(x*x+y*y);ice=np.clip((.2-r)/.05,0,1)[...,None];c=c*(1-ice)+np.array([222,230,236])*ice
    a=np.clip((1-r)*w/2,0,1)*255;return Image.fromarray(np.dstack([c,a]).astype('uint8'),'RGBA').resize((d,d),Image.LANCZOS)
def geo(t,e,D):
    im=dark();cx,cy,R=660,540,64;K=R/6378;Rg=(6378+35786)*K;w=26*t;a0=60
    seg(im,(0,0),(0,0),LN);arc(im,cx,cy,Rg,0,360,LN,1,2,1);g=polar(R*2).rotate(w,Image.BICUBIC);put(im,g,cx-R,cy-R)
    th=math.radians(a0+w);p=(cx+R*math.cos(th),cy-R*math.sin(th));q=(cx+Rg*math.cos(th),cy-Rg*math.sin(th));seg(im,p,q,AC,.75*ap(t,e(3)),2.5,1,16);circ(im,*p,8,AC,1);circ(im,*q,17,FG,1);circ(im,*q,28,FG,.35,2)
    a=ap(t,e(2)-.2);text(im,'静止軌道の高さ',1210,250,48,MU,a,'l',w=600);text(im,'35,786',1204,360,150,FG,a,'l',w=900);text(im,'km',1210+tw('35,786',150,900)+6,392,60,FG,a,'l',w=700)
    b=ap(t,e(4)-.1);text(im,'地球の自転と同じ速さ',1210,560,52,AC,b,'l',w=800);text(im,'地上からは、止まって見える',1210,650,46,FG,ap(t,e(5)-.1),'l',w=700);text(im,'理論値｜北極の真上から見た模式図（縮尺は実際の比率）',80,1000,34,MU,1,'l',w=500);return im
def balance(t,e,D):
    im=dark();x=760;yg=1010;y0=520;g=globesp_(620);put(im,g,x-g.width/2,1010+310-20-g.height/2-0);d1=out(e(0),e(2)+.4,t);d2=out(e(4)-.2,e(5)+.3,t)
    seg(im,(0,y0),(W,y0),LN,.8,2,1,18);text(im,'静止軌道',90,y0-40,42,MU,1,'l',w=600)
    seg(im,(x,y0),(x,y0+480*d1),(214,220,226),1,5);seg(im,(x,y0),(x,y0-440*d2),(214,220,226),1,5);rect(im,(x-40,y0-22,x+40,y0+22),FG,1,6)
    if d2>.9:circ(im,x,y0-440,20,FG,ss(.9,1,d2))
    a=ap(t,e(2)-.1);b=ap(t,e(5)-.1)
    for k in range(3):arrow(im,(x+90,y0+80+k*120),(x+90,y0+80+k*120+(60+k*20)),CY,a,8,1,28);arrow(im,(x+90,y0-70-k*120),(x+90,y0-70-k*120-(60+k*20)),AC,b,8,1,28)
    text(im,'重力',1080,y0+230,130,CY,a,'l',w=900);text(im,'地球へ引く',1086,y0+330,44,MU,a,'l',w=600);text(im,'遠心力',1080,y0-230,130,AC,b,'l',w=900);text(im,'外へ引く',1086,y0-130,44,MU,b,'l',w=600);src(im,'模式図');return im
def globesp_(d):
    w=round(d/(2*820/2200)/2)*2;return scaled(P+'globev.png',w,w)
def taper(t,e,D):
    im=dark();x=560;ya,yb=940,130;yg=560;seg(im,(120,yg),(1800,yg),LN,.9,2,1,18);text(im,'静止軌道',130,yg-40,42,MU,1,'l',w=600);u=ss(e(5)-.2,e(6)+.7,t) if D>9 else ss(e(4)-.2,e(5)+.7,t)
    f=lambda y:math.exp(-((y-yg)/260)**2)
    ys=[mix(ya,yb,k/60) for k in range(61)];hw=[mix(8,8+52*f(y),u) for y in ys]
    poly(im,[(x-w,y) for w,y in zip(hw,ys)]+[(x+w,y) for w,y in zip(hw[::-1],ys[::-1])],(190,200,208),1,1,fill=True);text(im,'地上側',x,1000,38,MU,1,w=600);text(im,'先端側',x,80,38,MU,1,w=600)
    p=out(.2,e(2)+.6,t);pts=[(960+300*f(y),y) for y in ys];poly(im,pts,CY,1,5,prog=p);seg(im,(960,ya),(960,yb),LN,1,2);text(im,'糸を引く力',1100,1000,42,CY,ap(t,.3),w=700)
    circ(im,1260,yg,15,AC,ap(t,e(2)));text(im,'最大',1310,yg-60,92,AC,ap(t,e(2)),'l',w=900)
    a=ap(t,e(3));text(im,'1975年 ピアソン',1310,250,60,FG,a,'l',w=800);text(im,'中央を太く、両端を細く',1310,335,44,MU,ap(t,e(5)),'l',w=600);src(im,'模式図',1);return im
def hammer(t,e,D):
    im=dark();w=t*150+20
    for cx,R,r0,r1,l in((430,250,42,36,'ハンマー投げ'),(1440,290,62,15,'地球と重り')):
        th=math.radians(w if cx<900 else w*.55);q=(cx+R*math.cos(th),540-R*math.sin(th))
        arc(im,cx,540,R,0,360,LN,.8,2,1);seg(im,(cx,540),q,(214,220,226),1,4)
        if cx<900:circ(im,cx,540,r0,(120,138,154));circ(im,*q,r1,(178,188,196))
        else:
            g=polar(r0*2).rotate(w*.55,Image.BICUBIC);put(im,g,cx-r0,540-r0);circ(im,*q,r1,FG)
        k=1.0+110/R*.9;arrow(im,(cx+(R+44)*math.cos(th),540-(R+44)*math.sin(th)),(cx+(R+130)*math.cos(th),540-(R+130)*math.sin(th)),AC,ap(t,.3),8,1,28);text(im,l,cx,1000,48,FG,1,w=700)
    text(im,'＝',915,540,120,MU,ap(t,.6),w=700);return im
def _grid(im,c=(38,66,104)):
    for x in range(0,W,60):seg(im,(x,0),(x,H),(120,160,205),.13 if x%300 else .26,1)
    for y in range(0,H,60):seg(im,(0,y),(W,y),(120,160,205),.13 if y%300 else .26,1)
@functools.lru_cache(None)
def _bp():
    im=grad((20,44,78),(14,32,60)).copy();_grid(im);return im
def blueprint(t,e,D,dash=0):
    im=_bp().copy();x=960;w=(226,236,246)
    if not dash:
        p=out(.5,3.6,t);seg(im,(x,960),(x,960-880*p),w,1,3);seg(im,(620,960),(1300,960),w,.9,3,out(0,.7,t))
        for y,s,k in((960-330,'静止軌道',.375),(80,'先端の重り',1)):a=ap(t,.5+3.1*(1-(1-k)**(1/3)));seg(im,(x-46,y),(x+46,y),w,a,3);text(im,s,x+80,y,42,w,a,'l',w=600)
        a=ap(t,e(2)-.1);text(im,'2012',420,500,220,w,a,w=900);text(im,'大林組の設計図',420,640,52,(170,200,230),a,w=600)
    else:
        u=ss(e(1),e(2)+.6,t);seg(im,(x,980),(x,60),w,1-u,3);seg(im,(x,980),(x,60),w,u,3,1,34);seg(im,(620,980),(1300,980),w,.9,3)
        a=ap(t,e(1));text(im,'前提',1120,480,60,(170,200,230),a,'l',w=700);text(im,'150 GPa の糸',1114,580,104,w,a,'l',w=900)
    return im
# ───── 縦断図
STN=[(0,'アース・ポート','海面'),(3900,'火星重力センター','3,900km'),(8900,'月重力センター','8,900km'),(23750,'低軌道衛星投入ゲート','23,750km'),(36000,'静止軌道ステーション','36,000km'),(57000,'火星連絡ゲート','57,000km'),(96000,'カウンターウェイト','96,000km')]
def column(im,c,k,x=620,cy=560,hi=None,lab=1,clim=None,wide=None,starts=None,top=96000):
    'c: 画面中央の高度km, k: px/km'
    Y=lambda km:cy-(km-c)*k;d=12756*k
    if Y(0)<H+20:
        yy=Y(0)
        if d<2600:g=globesp_(max(20,d));put(im,g,x-g.width/2,yy+d/2-g.height/2)
        else:
            w=d/(2*820/2200);q=2200/w;m=img(P+'globev.png').transform((W,H),Image.AFFINE,(q,0,1100-x*q,0,q,280-yy*q),Image.BICUBIC);im.paste(m.convert('RGB'),(0,0),m.getchannel('A'))
    y1=max(-5,Y(top))
    if y1<H:seg(im,(x,min(H+5,Y(0)+2)),(x,y1),(206,214,220),1,4)
    for km,s,v in STN:
        y=Y(km)
        if km>top or not -60<y<H+60:continue
        on=hi is None or km in hi;a=lab*(1 if on else .32);a*=(starts or {}).get(km,1)
        if a<=.01:continue
        if km==96000:rect(im,(x-26,y-26,x+26,y+26),FG,a,5)
        elif km==36000:rect(im,(x-34,y-20,x+34,y+20),FG,a,6)
        elif km:rect(im,(x-24,y-10,x+24,y+10),FG,a,4)
        yl=y if km else y-40;seg(im,(x+50,y),(x+150,yl),LN,a,2);big=on and hi is not None
        text(im,v,x+170,yl-(26 if big else 18),88 if big else 46,AC if big else FG,a,'l',w=900);text(im,s,x+173,yl+(44 if big else 26),42 if big else 34,FG if big else MU,a,'l',w=600)
    if clim is not None:
        y=Y(clim);rect(im,(x-17,y-26,x+17,y+26),AC,1,6);rect(im,(x-30,y-6,x+30,y+6),AC,1,3)
    return Y
def spacec(t):return full(img(P+'space_plain.png'),1.03,.5,.5)
def alt(t,e,D,m='two'):
    im=spacec(t)
    if m=='two':
        z=ss(.1,e(1)+.2,t);z2=ss(e(2)-.3,e(3)+.6,t);k=mix(.012,.0083,z2);c=mix(mix(5000,33000,z),50500,z2)
        column(im,c,k,hi={36000} if t<e(2) else {36000,96000},starts={0:1,3900:0,8900:0,23750:0,57000:0,36000:ap(t,e(0)+.5),96000:ap(t,e(3)-.3)})
        text(im,'公式構想値（2012年）｜縮尺は実際の比率',80,86,38,MU,1,'l',w=600)
        a=ap(t,e(5) if D>10 else e(4)+.8);text(im,'一本の線',1400,880,84,FG,0,'l',w=900);return im
    a,b=((0,3900) if m=='mars' else (3900,8900));u=ss(.2,(e(1) if m=='mars' else e(1))+.6,t);k=mix(.085,.055,u if m=='mars' else 1);c=mix(a+1500,b,u)
    column(im,c,k,hi={b} if t>e(1)-.6 else set(),clim=mix(a,b,u),starts={0:.9});hx=1330
    s1,s2,g=('体の重さが火星と同じ','地上の約38%',.38) if m=='mars' else('体の重さが月と同じ','地上の約16%',.16);q=ap(t,e(2) if m=='mars' else e(1));
    y=330;text(im,s1,hx,y,50,FG,q,'l',w=800);rect(im,(hx,y+60,hx+440,y+92),(46,60,76),q,5);rect(im,(hx,y+60,hx+440*mix(1,g,out(e(2) if m=='mars' else e(1),(e(2) if m=='mars' else e(1))+1.2,t)),y+92),AC,q,5);text(im,s2,hx,y+140,44,AC,q,'l',w=700)
    if m=='moon':text(im,'訓練・研究の施設',hx,y+230,40,MU,ap(t,e(3)),'l',w=600)
    src(im,'公式構想値（2012年）');return im
# ───── 3章
def width(t,e,D):
    im=dark();u=ss(e(5)-.1,e(5)+.9,t)
    text(im,'糸の幅',960,120,52,MU,1,w=600);X=(360,1080,1560)
    for x,v,s,k in((X[0],18,'地上',1),(X[1],48,'静止軌道',2),(X[2],36,'先端',3 if D<20 else 3)):
        ek=e(k) if k<4 else 0;a=ap(t,[e(1)-.1,e(2)-.1,e(3)-.1][k-1]);f=1 if k==1 else 1-.75*u;w=v*8.6
        rect(im,(x-w/2,230,x+w/2,620),(150,162,172),a*f,2)
        for j in range(5):seg(im,(x-w/2+w*(j+.5)/5,230),(x-w/2+w*(j+.5)/5,620),(120,132,142),a*f*.6,1)
        text(im,f'{v}',x-24,740,130,AC if k==1 else FG,a*f,w=900);text(im,'mm',x+tw(str(v),130,900)/2-6,768,48,FG,a*f,'l',w=700);text(im,s,x,850,46,MU,a*f,w=600)
    if u>0:   # 切手: 18.5×22.5mm
        x0,y0,w,h=560,330,18.5*8.6,22.5*8.6;a=ss(.2,.9,u);rect(im,(x0,y0,x0+w,y0+h),(240,236,226),a)
        for j in range(12):
            for (px,py) in((x0+w*(j+.5)/12,y0),(x0+w*(j+.5)/12,y0+h)):circ(im,px,py,3.4,(17,25,35),a)
        for j in range(15):
            for px in(x0,x0+w):circ(im,px,y0+h*(j+.5)/15,3.4,(17,25,35),a)
        rect(im,(x0+16,y0+16,x0+w-16,y0+h-16),(74,126,156),a);circ(im,x0+w*.62,y0+h*.42,22,(238,196,110),a);poly(im,[(x0+16,y0+h-16),(x0+w*.42,y0+h*.5),(x0+w*.66,y0+h-16)],(44,84,104),a,1,fill=True)
        text(im,'切手の幅',x0+w/2,y0+h+60,46,FG,a,w=700)
    text(im,'公式構想値（2012年）｜同じ縮尺で描画',80,1000,36,MU,1,'l',w=500);return im
def thin(t,e,D):
    im=dark();a=ap(t,.05);text(im,'最初の糸の厚さ',1330,300,50,MU,a,w=600);num(im,'4','マイクロメートル',1330,430,200,AC,ap(t,e(2)-.2))
    b=ap(t,e(3)-.3);R=330;cx,cy=520,540;circ(im,cx,cy,R,(92,70,56),b);circ(im,cx,cy,R*.96,(120,93,74),b);circ(im,cx,cy,R*.22,(96,72,58),b);text(im,'髪の毛（約80μm）',cx,940,46,FG,b,w=700)
    c=ap(t,e(2));h=R*2/20;x1=mix(960,1700,out(e(2),e(2)+.7,t));rect(im,(960,640,x1,640+h),AC,c);text(im,'糸の断面（同じ縮尺）',1330,740,42,FG,c,w=600)
    text(im,'約20分の1',1330,860,84,FG,ap(t,e(4)-.1),w=900);src(im,'公式構想値（2012年）・髪の毛の太さは目安');return im
def deploy(t,e,D):
    im=spacec(t);x=700;cy=500;k=.0078;c=48000;Y=lambda km:560-(km-c)*k;g=globesp_(12756*k);put(im,g,x-g.width/2,Y(0)+12756*k/2-g.height/2)
    seg(im,(120,Y(36000)),(1750,Y(36000)),CY,.5,2,1,16);text(im,'静止軌道',130,Y(36000)-36,40,CY,.9,'l',w=600)
    u=ss(e(0)+.2,e(2)-.2,t);d=ss(e(2)-.1,e(4)+.2,t);up=ss(e(4)-.2,D-.2,t);top=mix(36000*u,96000,up) if u>=1 else 36000*u;bot=36000*(1-.93*max(d,0)) 
    if u<1:seg(im,(x,Y(0)),(x,Y(top)),MU,.7,2,1,14)
    else:seg(im,(x,Y(top)),(x,Y(mix(bot,1500,up))),(220,226,232),1,4)
    y=Y(top);rect(im,(x-34,y-14,x+34,y+14),AC,1,5);rect(im,(x-84,y-5,x-40,y+5),(90,140,210),1);rect(im,(x+40,y-5,x+84,y+5),(90,140,210),1)
    text(im,'建設船',x+130,y,46,AC,1,'l',w=800)
    a=ap(t,e(2)+.2);arrow(im,(x-90,Y(30000)),(x-90,Y(16000)),FG,a,7,1,26);text(im,'糸を地球へ',x-130,Y(23000),56,FG,a,'r',w=800);b=ap(t,e(5));arrow(im,(x-90,Y(46000)),(x-90,Y(66000)),AC,b,7,1,26);text(im,'船は反対側へ',x-130,Y(56000),56,AC,b,'r',w=800)
    text(im,'電気推進で上昇',x+300,Y(18000),46,MU,ap(t,e(1)-.3)*(1-ap(t,e(3))),'l',w=600);src(im,'公式構想（2012年）｜模式図');return im
def mass(t,e,D,st=0):
    im=dark();cable(im,460,0,H,1.6,1,False);text(im,'最初の糸の質量',1100,330,50,MU,1,w=600);num(im,'20','トン',1100,500,300,AC,ap(t,e(1)-.4));text(im,'まだ、人は乗れない',1100,760,72,FG,ap(t,e(2)),w=800);src(im,'公式構想値（2012年）');return im
def layers(t,e,D):
    im=dark();E3=e(3)+.5;n=max(1,round(510*ss(0,E3,t)**1.5)) if t<E3 else 510;h=max(2,1.0115**n/341*250);y=800;x0,x1=230,1000
    N=min(40,max(1,int(h/6)));rect(im,(x0,y-h,x1,y),(156,168,178),1,2)
    for j in range(1,N):seg(im,(x0,y-h*j/N),(x1,y-h*j/N),(106,120,132),1,1.5)
    q=(t*3)%1
    if t<E3:rect(im,(x0,y-h-40*(1-q)-6,x1,y-h-40*(1-q)),AC,.9)
    text(im,'断面（模式図）',(x0+x1)/2,870,40,MU,1,w=500);text(im,'貼り重ねた回数',1430,360,50,MU,1,w=600);num(im,f'{n}','回',1430,520,260,AC,1);text(im,'1回で約1.15%ずつ',1430,730,56,FG,1,w=700);src(im,'公式構想値（2012年・2021年）');return im
def grow(t,e,D):
    im=dark();u=ss(e(0)+.6,e(1)+1.2,t);v=ss(e(2)+.3,e(3)+1.0,t);th=.004*(1380/4)**u;ms=20*350**v
    text(im,'厚さ',300,330,56,MU,1,'l',w=600);s=f'{th*1000:.0f}' if th<.1 else f'{th:.2f}';num(im,s,'マイクロメートル' if th<.1 else 'ミリメートル',300,460,210,AC,1,'l')
    a=ap(t,e(2)-.1);text(im,'質量',300,690,56,MU,a,'l',w=600);num(im,f'{ms:,.0f}' if v<1 else '7,000','トン',300,820,210,AC,a,'l')
    h=6+390*(th/1.38);rect(im,(1530,900-h,1700,900),(156,168,178),1,2);text(im,'断面',1615,950,36,MU,1,w=500);src(im,'公式構想値（2012年・2021年）');return im
def ratio(t,e,D):
    im=dark();x0=360;a=ap(t,e(2));b=ap(t,e(3));L=1080;text(im,'糸',x0-50,400,90,FG,1,'r',w=900);text(im,'重り',x0-50,660,90,FG,1,'r',w=900)
    g=out(0,e(2),t);wob=1+.02*math.sin(t*2.2)*(1-ap(t,e(4)));rect(im,(x0,340,x0+L*mix(.25,1,g)*wob,460),(150,164,176),1,4);rect(im,(x0,600,x0+L*.92*mix(.25,1,g)*wob,720),AC,1,4)
    text(im,'1',x0+L+60,400,140,FG,a,'l',w=900);text(im,'0.92',x0+L*.92+60,660,140,AC,b,'l',w=900);text(im,'工事のあいだ、ずっとこの比率を守る',960,900,56,FG,ap(t,e(4)),w=700);src(im,'公式構想値（2012年）');return im
def big(t,e,D,s='150',u='GPa',l='',src='公式構想値'):
    im=grad((10,14,21),(22,31,43)).copy();text(im,l,960,290,56,MU,ss(0,.3,t),w=600);num(im,s,u,960,540,380,AC,ap(t,.15,.3));text(im,src,960,850,40,MU,ap(t,.5),w=500);return im
# ───── 4章
HD=[(2000,.159,'0.159'),(2024,8.2,'8.2'),(2024,14.0,'14.0'),(2026,12.5,'12.5')]
def hist(t,e,D,st=0):
    im=dark();x0,x1,y0,y1=260,1640,900,170;X=lambda y:x0+(y-1998)/(2028-1998)*(x1-x0)
    if st==0:z=ss(e(6 if D>99 else 4)+.2,D-.1,t) if D>99 else 0
    mx=16;Y=lambda v:y0-v/mx*(y0-y1)
    for v in(0,5,10,15):seg(im,(x0,Y(v)),(x1,Y(v)),LN,.55 if v else 1,1.5);text(im,str(v),x0-26,Y(v),38,MU,1,'r',w=500)
    text(im,'GPa',x0-26,y1-30,34,MU,1,'r',w=500)
    for y in(2000,2010,2020):text(im,f'{y}',X(y),y0+48,38,MU,1,w=500)
    tt=[e(1)-.2,e(3)-.2 if D>10 else e(3),e(5)-.4,None] if st==0 else [e(2)-.1,None,None,e(4)-.2]
    P_=[];
    for (y,v,s),q in zip(HD,tt):
        if q is None:continue
        a=ap(t,q);h=v==14
        col=AC if not h else CY
        if st==0 or y in(2000,2026):
            if P_ and not h:arrow(im,P_[-1],(X(y),Y(v)),AC,.6,3,out(q-.5,q+.1,t),2)
            circ(im,X(y),Y(v),15*mix(1.8,1,a),col,a,0 if not h else 5);P_.append((X(y),Y(v)))
            text(im,s,X(y)-34 if y>2000 else X(y)+30,Y(v)-(10 if v>1 else 50),100,col,a,'r' if y>2000 else 'l',w=900)
            if h:text(im,'瞬間的に引いた場合',X(y)-40,Y(v)+66,34,CY,a,'r',w=600)
    if st==0:
        a=ap(t,D-1.6);rect(im,(1010,730,1640,850),(30,42,55),a,8);text(im,'設計の前提は 150 — この図の約10倍上',1325,790,34,FG,a,w=700)
    else:text(im,'数字は、動いている',960,540,96,FG,ap(t,.3)*(1-ss(e(2)-.4,e(2)-.1,t)),w=900);a=ap(t,e(5)-.1);text(im,'約80倍',700,430,190,AC,a,w=900)
    src(im,'実測値｜長い糸にしたCNTの引張強度');return im
def head(im,s,t,end,sz=92):text(im,s,960,540,sz,FG,ap(t,.05)*(1-ss(end,end+.25,t)),w=900)
def hang765(t,e,D):
    o=_jp();z=1.0;im=o.copy();Lo=lambda lo,la:((lo-136.2)*145*math.cos(math.radians(35.7))+960,(35.7-la)*145+540);K=145/111.2
    T=Lo(139.77,35.68);Hi=Lo(132.46,34.39);p=out(e(2)-.2,e(3)+.4,t);dx,dy=Hi[0]-T[0],Hi[1]-T[1];n=math.hypot(dx,dy);L=765*K;E=(T[0]+dx/n*L,T[1]+dy/n*L)
    seg(im,T,E,AC,ap(t,e(2)-.3),7,p);circ(im,*T,12,FG);text(im,'東京',T[0]+24,T[1]+44,44,FG,1,'l',w=800,shadow=1);b=ap(t,e(4)-.1);circ(im,*Hi,12,FG,b);text(im,'広島',Hi[0],Hi[1]+56,44,FG,b,w=800,shadow=1)
    a=ap(t,e(1));text(im,'自分の重さで切れるまで',90,200,48,FG,a,'l',w=700,shadow=1);num(im,'765','km',88,330,180,AC,ap(t,e(3)-.1),'l');text(im,'破断長｜重さ当たりの強さからの換算値',90,1000,36,MU,1,'l',w=500);return im
@functools.lru_cache(None)
def _jp():
    o=np.asarray(img(P+'japan.png').convert('L')).astype(np.float32)[...,None]/255;c=np.array([24,40,56])*(1-o)+np.array([66,86,100])*o+np.random.default_rng(3).normal(0,1,(H,W))[...,None];return Image.fromarray(np.clip(c,0,255).astype('uint8'))
def scale36(t,e,D):
    im=dark();x=200;y=560;z=ss(e(1)-.2,e(2)+.7,t);full_=1500;k=mix(1300/765,full_/36000,z**.35 if z>0 else 0);L7=765*k;L36=36000*k
    if L36>0:seg(im,(x,y+120),(min(W+20,x+L36),y+120),CY,ss(.02,.2,z),10)
    seg(im,(x,y),(x+max(3,L7),y),AC,1,14);text(im,'765 km',x if z<.5 else x,y-90,mix(120,80,z),AC,1,'l',w=900);text(im,'いまの糸が耐える長さ',x+4,y-90-mix(100,70,z),40,MU,1,'l',w=600)
    a=ap(t,e(2)-.1);text(im,'36,000 km',x+full_,y+220,130,CY,a,'r',w=900);text(im,'静止軌道までの距離',x+full_,y+315,42,MU,a,'r',w=600);return im
def need(t,e,D):
    im=dark();x=560;U=1080/72.634
    R=[(300,'必要（余裕を含む）',72.634,'72.6',e(2),(132,150,166)),(540,'いまの最新の糸',7.5,'7.5',e(4),AC),(780,'必要（余裕なし）',48.423,'48.4',e(7),(100,118,134))]
    for y,s,v,l,q,c in R:
        a=ap(t,q-.1);w=v*U*out(q,q+.8,t);text(im,s,x-40,y,46,FG,a,'r',w=700);rect(im,(x,y-52,x+w,y+52),c,a,4);text(im,l,x+w+26,y,96,AC if v<8 else FG,a,'l',w=900)
    b=ap(t,e(5));text(im,'約9.7倍',x+520,540,110,AC,b,'l',w=900);c=ap(t,e(9)-.1);text(im,'約6.5倍',x+48.423*U+300,780,86,AC,c,'l',w=900)
    head(im,'必要な強さは、いくつか',t,e(2)-.35);text(im,'安全のための余裕（1.5倍）込み',x+20,300,36,(20,28,38),ap(t,e(3)),'l',w=800);src(im,'第三者試算（2026年）｜重さ当たりの強さ MJ/kg');return im
def loop(t,e,D):
    im=dark();w=mix(12,150,ss(e(2),D-.3,t)**1.6);x=420;rect(im,(x-w,140,x+w,940),(156,168,178),1,4)
    for k in(-1,1):seg(im,(x+k*w,140),(x+k*w,940),FG,1,3)
    text(im,'糸',x,1000,44,MU,1,w=600);cx,cy,R=1290,540,270;a1,a2=ap(t,e(1)-.2),ap(t,e(4)-.1);n=[(cx,cy-R,'太くする',a1,AC),(cx,cy+R,'重くなる',a2,CY)]
    sp=(t*70)%360
    for k,(st,aa) in enumerate(((60,a2),(240,ap(t,e(6)-.1)))):
        s0=st;arc(im,cx,cy,R,s0,s0-120,LN,aa,6);u=(t*.7+k*.5)%1;th=math.radians(s0-120*u);circ(im,cx+R*math.cos(th),cy-R*math.sin(th),13,FG,aa)
        th=math.radians(s0-120);hx,hy=cx+R*math.cos(th),cy-R*math.sin(th);tx,ty=math.sin(th),math.cos(th);arrow(im,(hx-tx*30,hy-ty*30),(hx+tx*14,hy+ty*14),FG,aa,6,1,34)
    for px,py,s,a,c in n:rect(im,(px-210,py-72,px+210,py+72),(24,34,46),a,12);rect(im,(px-210,py-72,px+210,py+72),c,a,12,3);text(im,s,px,py,82,c,a,w=900)
    text(im,'終わらない',cx,cy,70,FG,ap(t,e(7)),w=800);src(im,'模式図');return im
def area(t,e,D):
    im=dark();z=ss(e(3)-.5,e(3)+1.1,t);s=mix(150,9,z);S=s*math.sqrt(16100);x,y=330,800;q=ss(.05,.5,z)
    if q>0:rect(im,(720,900-S,720+S,900),(120,62,40),q);rect(im,(720,900-S,720+S,900),RD,q,0,4)
    rect(im,(x-s/2,900-s,x+s/2,900),AC,ap(t,.4));text(im,'地上の断面',x,960,42,FG,ap(t,.4),w=600);text(im,'静止軌道の断面',780,960,42,FG,q,'l',w=600)
    a=ap(t,e(3)-.05);num(im,'16,100','倍',1300,420,220,FG,a);text(im,'断面積の比',1300,590,50,(240,206,190),a,w=600);src(im,'第三者試算（2026年）｜いまの糸');return im
def curve(t,e,D):
    im=dark();x0,x1,y0,y1=260,1720,900,170;X=lambda v:x0+(v-5)/(75-5)*(x1-x0);Y=lambda r:y0-math.log10(r)/5*(y0-y1)
    for k in range(5):seg(im,(x0,Y(10**k)),(x1,Y(10**k)),LN,.5 if k else 1,1.5);text(im,('1','10','100','1,000','1万')[k]+'倍',x0-22,Y(10**k),36,MU,1,'r',w=500)
    for v in(10,20,30,40,50,60,70):text(im,str(v),X(v),y0+44,34,MU,1,w=500)
    text(im,'糸の強さ（MJ/kg）→',x1,y0+100,38,MU,1,'r',w=600)
    f=lambda v:math.exp(72.634/v);V=[7.5+(72.634-7.5)*k/160 for k in range(161)];poly(im,[(X(v),Y(f(v))) for v in V],(132,150,166),1,4)
    v=mix(7.5,15,ss(e(0)+.1,e(1)+.1,t));v=mix(v,36.3,ss(e(2)+.2,e(3)+.2,t));v=mix(v,72.634,ss(e(4)+.4,D-.3,t))
    pts=[(X(q),Y(f(q))) for q in V if q<=v]
    if len(pts)>1:poly(im,pts,AC,1,8)
    circ(im,X(v),Y(f(v)),18,AC)
    for v0,s,q,dx in((7.5,'16,100倍',-.5,40),(15,'127倍',e(1),44),(36.3,'7.4倍',e(3),30)):a=ap(t,q);circ(im,X(v0),Y(f(v0)),9,FG,a);text(im,s,X(v0)+dx,Y(f(v0))-46,84 if v0>8 else 60,FG if v0>8 else MU,a,'l',w=900)
    a=ap(t,D-1.7);text(im,'約2.7倍',X(72.6)-10,Y(2.7)-80,64,AC,a,'r',w=900);src(im,'第三者試算（2026年）｜静止軌道と地上の断面積の比');return im
def ao(t,e,D):
    im=dark();r=np.random.default_rng(6);x=1240
    n=70
    for k in range(n):
        y=r.uniform(-40,H+40);sp=r.uniform(200,420);ph=r.uniform(0,1);q=(ph+t*sp/1500)%1;px=-60+q*(x+60);hit=q>.985
        circ(im,px,y+18*math.sin(t+k),9,CY,.85 if not hit else .3)
    pts=[]
    for j in range(121):
        y=j*9;d=6+26*ss(0,D,t)*(.5+.5*math.sin(j*1.9)*math.sin(j*.7+2));pts.append((x+d,y))
    poly(im,pts+[(x+190,H),(x+190,0)],(62,66,74),1,1,fill=True);poly(im,pts,(150,160,170),1,3)
    for j in range(9):seg(im,(x+60+j*0,j*130-60),(x+190,j*130+70),(84,90,100),1,2)
    text(im,'CNTの糸',x+240,250,48,FG,1,'l',w=700);text(im,'ばらばらの酸素原子',120,250,60,CY,ap(t,e(1)-.3),'l',w=800,shadow=1);text(im,'糸を、傷つける',120,840,120,FG,ap(t,e(3)-.1),'l',w=900,shadow=1.3);src(im,'模式図');return im
def expo(t,e,D):
    im=dark();x=560;U=900/769
    for k,(y,s,v,h) in enumerate(((300,'背中側',384,0),(500,'前面',484,1),(700,'背中側',769,0))):
        q=.05+k*.45;a=ap(t,q);rect(im,(x,y-42,x+v*U*out(q,q+.9,t),y+42),(120,138,154) if not h else CY,a,4);text(im,s,x-40,y,52,FG,a,'r',w=700);text(im,f'{v}日',x+v*U+28,y,72,FG,ap(t,q+.6),'l',w=900)
        b=ap(t,e(1)-.2+k*.12);arrow(im,(x+30+0,y-22),(x+30,y+26),RD if 1 else FG,0);
    b=ap(t,e(3)-.2);text(im,'すべてで強さが低下',960,870,84,RD,b,w=900);text(im,'傷みは前面のほうが大きい',960,960,44,MU,ap(t,e(4)),w=600);src(im,'実証｜「きぼう」船外での曝露日数');return im
def coat(t,e,D):
    im=dark();cx,cy=1200,540;R=250;c=out(e(1)-.2,e(2)+.2,t);circ(im,cx,cy,R,(58,62,70))
    r=np.random.default_rng(3)
    for k in range(60):
        a,q=r.uniform(0,6.28),R*.92*math.sqrt(r.uniform(0,1));circ(im,cx+q*math.cos(a),cy+q*math.sin(a),17,(84,90,100),1,3)
    arc(im,cx,cy,R+16,180,180-360*c,AC,1,24)
    for k in range(26):
        th=r.uniform(-1,1)*1.2+math.pi;ph=r.uniform(0,1);q=(ph+t*.32)%1;d=mix(1000,R+44,min(1,q/.6)) if q<.6 else mix(R+44,700,(q-.6)/.4);t2=th+(0 if q<.6 else (q-.6)*1.4*(1 if k%2 else -1));circ(im,cx+d*math.cos(t2),cy+d*math.sin(t2),9,CY,1 if q<.6 else 1-(q-.6)/.4)
    text(im,'被覆',cx+R+70,330,72,AC,ap(t,e(1)),'l',w=900);text(im,'金属系・ケイ素系',cx+R+72,410,38,MU,ap(t,e(1)),'l',w=600);text(im,'糸の断面',cx,890,44,MU,1,w=600);text(im,'2019年〜',110,250,90,FG,ap(t,.2),'l',w=900);text(im,'第2回の宇宙実験',114,340,46,MU,ap(t,.3),'l',w=600);text(im,'検証の途上',110,850,84,FG,ap(t,e(2)+.6),'l',w=900);return im
def short(t,e,D):
    im=dark();r=np.random.default_rng(9)
    for k in range(64):
        x,y=r.uniform(100,1820),r.uniform(170,720);a=r.uniform(-.5,.5)+.1*math.sin(t*.8+k);l=r.uniform(26,70);seg(im,(x-l*math.cos(a),y-l*math.sin(a)),(x+l*math.cos(a),y+l*math.sin(a)),(150,162,172),ap(t,k*.012),5)
    text(im,'1ミリメートル以下',960,850,120,FG,ap(t,e(4)-.1),w=900,shadow=1);text(im,'いま大量に作られているCNT',960,950,42,MU,ap(t,e(2)),w=600);return im
def long(t,e,D):
    im=dark();y=520;p=out(.1,1.8,t);z=ss(e(2)-.2,e(2)+.8,t);seg(im,(120,y),(120+1900*p,y),(214,222,230),1-z,5);seg(im,(120,y),(W+20,y),(214,222,230),z,5,1,46,t*30)
    seg(im,(120,y-40),(120,y+40),FG,1,4);num(im,'96,000','km',960,330,200,AC,ap(t,e(1)-.1));text(im,'切れ目なく作る方法は、まだない',960,740,84,FG,ap(t,e(2)),w=900);src(im,'連続製造は未確立');return im
def four(t,e,D):
    im=dark();S=('強さ','軽さ','長さ','耐久性');P4=[(690,400),(1230,400),(690,700),(1230,700)];z=ss(e(4),e(5)+.5,t)
    for k,(s,(x,y)) in enumerate(zip(S,P4)):
        a=ap(t,e(k));dx,dy=(960-x)*.34*z,(550-y)*.24*z;circ(im,x+dx,y+dy,205,(50,70,90),a*.65);circ(im,x+dx,y+dy,205,CY if 0 else (140,160,178),a,3);text(im,s,x+dx*1.0+(x-960)*.12*z,y+dy+(y-550)*.2*z,80,FG,a,w=900)
    a=ap(t,e(5)-.1);text(im,'なし',960,550,96,RD,a,w=900,shadow=1.4);text(im,'四つを同時に満たす糸',960,1000,52,FG,ap(t,e(4)),w=700);return im
# ───── 5章
def load(t,e,D):
    im=dark();head(im,'同じ100トンの施設を、糸に置く',t,e(3)-1.35)
    for x,s,h,v,q in((560,'火星の高さ','3,900km',38,e(3)),(1360,'月の高さ','8,900km',16,e(5))):
        a=ap(t,q-1.2 if v==38 else e(4)-.1);n=v*out(q-.4,q+.6,t);ext=n*3.0;y=230;seg(im,(x-120,y),(x+120,y),MU,a,5)
        pts=[(x+(24 if j%2 else -24)*(0<j<14),y+(170+ext)*j/14) for j in range(15)];poly(im,pts,(190,200,208),a,4);yb=y+170+ext;rect(im,(x-110,yb,x+110,yb+130),(72,90,108),a,8);text(im,'100トン',x,yb+66,46,FG,a,w=800)
        text(im,s,x,130,50,FG,a,w=800);text(im,h,x+0,185,34,MU,a,w=600);num(im,f'{n:.0f}','トン分',x,810,170,AC,a)
    text(im,'糸にかかる重さ',960,810,42,MU,ap(t,e(1)),w=600);text(im,'昇るほど、軽くなる',960,980,60,FG,ap(t,e(6)),w=800);return im
def leogate(t,e,D):
    im=spacec(t);x,k=1180,.0275;cx,cy=x,980;R=6378*k;g=globesp_(2*R);put(im,g,cx-g.width/2,cy-g.height/2);Y=lambda km:cy-(6378+km)*k
    seg(im,(x,Y(0)),(x,0),(206,214,220),1,4);y=Y(23750);rect(im,(x-28,y-12,x+28,y+12),AC,1,5);text(im,'23,750km',x+70,y-20,92,AC,1,'l',w=900);text(im,'低軌道衛星投入ゲート',x+73,y+52,42,FG,1,'l',w=600)
    # 放した荷物の楕円軌道 (遠地点23,750km, 近地点300km)
    ra,rp=(6378+23750)*k,(6378+300)*k;A=(ra+rp)/2;E_=(ra-rp)/(ra+rp);B=A*math.sqrt(1-E_*E_);u=ss(e(1)-.1,D-1.7,t);pts=[]
    for j in range(81):
        th=math.pi*j/80;pts.append((cx-B*math.sin(th),cy-(ra-A)-A*math.cos(th)))
    n=max(1,int(81*u));poly(im,pts[:max(2,n)],AC,.9 if u>0 else 0,4);px,py=pts[min(80,int(80*u))]
    if u<1:circ(im,px,py,11,FG,ap(t,e(1)-.2))
    v=ss(D-1.7,D-1.5,t);arc(im,cx,cy,rp+3,0,360,CY,v*.9,4)
    if v>0:
        th=math.radians(270+130*(t-D+1.7)*2.2);circ(im,cx+rp*math.cos(th),cy-rp*math.sin(th),11,FG,v)
    text(im,'低い軌道を回る衛星に',130,600,64,CY,ap(t,e(2)),'l',w=800,shadow=1);src(im,'公式構想値（2012年）｜縮尺は実際の比率');return im
def payload(t,e,D):
    im=dark();x0,x1=260,1660;u=out(.1,.8,t);v=out(e(1)-.1,e(1)+.8,t);rect(im,(x0,470,x0+(x1-x0)*u,640),(70,86,102),1,8);rect(im,(x0,470,x0+(x1-x0)*.7*v,640),AC,ap(t,e(1)-.15),8)
    num(im,'100','トン',960,310,190,FG,ap(t,.15));text(im,'総重量',430,330,52,MU,ap(t,.1),w=600);a=ap(t,e(1));text(im,'人や荷物 70トン',x0+490,555,84,(24,28,34),a,w=900);text(im,'機体 30トン',x1-210,555,54,FG,ap(t,e(1)+.4),w=700);src(im,'公式構想値（2012年）｜積載を含めた総質量');return im
def convoy(t,e,D):
    im=spacec(t);x=960;im2=im;cable(im,x,0,H,5,1,False)
    for k in range(-1,5):
        y=H-((k*330+t*60)%1650)+150;rect(im,(x-32,y-48,x+32,y+48),FG,1,10);rect(im,(x-84,y-12,x+84,y+12),(120,140,160),1,3)
    y0=H-((0*330+t*60)%1650)+150
    text(im,'約2日半ごと',1180,470,110,AC,ap(t,.1),'l',w=900);text(im,'12,000km間隔',1186,580,52,FG,ap(t,.4),'l',w=700);src(im,'公式構想値（2012年）');return im
def days(t,e,D):
    im=spacec(t);x0,x1,y=230,1690,620;seg(im,(x0,y),(x1,y),LN,1,6);u=ss(0,D-.7,t);seg(im,(x0,y),(x0+(x1-x0)*u,y),AC,1,8)
    for k in range(9):xx=x0+(x1-x0)*k/8;seg(im,(xx,y-20),(xx,y+20),FG if u>=k/8 else LN,1,3)
    n=min(8,int(u*8)+1);num(im,f'{n}','日目',960,380,260,FG,1);text(im,'地上',x0,y+76,46,MU,1,w=600);text(im,'静止軌道',x1,y+76,46,MU,1,w=600);xx=x0+(x1-x0)*u;circ(im,xx,y,22,AC);text(im,'時速200kmで、休まず昇って',960,860,56,FG,ap(t,.4),w=700);src(im,'公式構想値（2012年）');return im
def gap7(t,e,D):
    im=dark();x0,x1,y=230,1690,560;U=(x1-x0)/36000;seg(im,(x0,y),(x1,y),LN,1,10);seg(im,(x1,y-70),(x1,y+70),FG,1,5);text(im,'静止軌道',x1,y-110,46,FG,1,w=700);text(im,'36,000km',x1,y+110,52,FG,1,w=800);text(im,'地上',x0,y+110,46,MU,1,w=600)
    text(im,'2021年の論文',x0,130,52,MU,ap(t,.2),'l',w=700);text(im,'時速120km',x0,240,100,FG,ap(t,e(1)),'l',w=900);text(im,'× 7日',x0+tw('時速120km',100,900)+40,240,100,FG,ap(t,e(2)-.1),'l',w=900);u=ss(e(2)+.3,e(4)+.1,t);xe=x0+20160*U*u;seg(im,(x0,y),(xe,y),AC,1,14);circ(im,xe,y,20,AC,ap(t,e(2)));text(im,'約20,000km',x0+20160*U,y-90,84,AC,ap(t,e(4)-.3),w=900)
    a=ap(t,e(4));seg(im,(x0+20160*U+30,y),(x1-10,y),RD,a,6,1,24);text(im,'届かない',(x0+20160*U+x1)/2+20,y+80,64,RD,a,w=900);text(im,'資料のあいだに残る食い違い',960,870,64,FG,ap(t,e(5)),w=800);text(im,'2021年の論文の記載から、本作で計算',80,1000,36,MU,1,'l',w=500);return im
def body(im,x,y,s,a=1,r=0):
    c=(214,222,230);R=lambda px,py:(x+s*(px*math.cos(r)-py*math.sin(r)),y+s*(px*math.sin(r)+py*math.cos(r)))
    circ(im,*R(0,-1.0),.24*s,c,a)
    for p in([(0,-.7),(0,.15)],):seg(im,R(*p[0]),R(*p[1]),c,a,.36*s)
    for pts,w in((((-.1,-.6),(-.55,-.25),(-.75,-.62)),.15),(((.1,-.6),(.52,-.2),(.86,-.38)),.15),(((-.08,.1),(-.38,.62),(-.22,1.12)),.18),(((.08,.1),(.42,.5),(.66,.98)),.18)):
        q=[R(*p) for p in pts];poly(im,q,c,a,w*s)
        for p in q:circ(im,*p,w*s/2,c,a)
    for p in((0,-.7),(0,.15)):circ(im,*R(*p),.18*s,c,a)
def float_(t,e,D):
    im=spacec(t);x,y=960,560;k=1-ss(e(2)-.6,e(2)+.4,t);body(im,x,y+10-26*math.sin(t*.9)-40*(1-k),170,1,.10*math.sin(t*.7)+.12*(1-k));arrow(im,(x-360,460),(x-360,mix(500,720,k)),CY,max(.0,k),12,1,40);arrow(im,(x+360,660),(x+360,mix(620,400,k)),AC,max(.0,k),12,1,40)
    text(im,'重力',x-360,400,60,CY,1-.4*(1-k),w=800);text(im,'遠心力',x+360,740,60,AC,1-.4*(1-k),w=800);b=ap(t,e(2)-.1);text(im,'釣り合う',960,920,96,FG,b,w=900);return im
def gate(t,e,D):
    im=spacec(t);cy=640;d=118;x=170;L=96000/12756*d*.95;xe=x+d/2+L;seg(im,(x+d*.45,cy),(xe,cy),(210,216,222),1,3);g=globesp2(d);put(im,g,x-g.width/2,cy-g.height/2);rect(im,(xe-14,cy-14,xe+14,cy+14),FG,1,4)
    u=out(.2,D-.4,t);pts=[(xe+q*820,cy-(q**1.7)*430) for q in [j/60 for j in range(61)]];poly(im,pts,AC,1,5,prog=max(.04,u));p=pts[min(60,int(60*u))];circ(im,*p,12,FG)
    pts=[(xe+q*800,cy-(q**1.6)*150) for q in [j/60 for j in range(61)]];poly(im,pts,AC,.6,3,prog=max(.04,u))
    text(im,'木星・小惑星へ',1500,300,72,AC,ap(t,.5),w=900,shadow=1);text(im,'96,000km',xe,cy+80,60,FG,1,w=900);src(im,'公式構想値（2012年）｜太陽系資源探査ゲート');return im
def globesp2(d):
    w=round(d/(2*820/2200)/2)*2;return scaled(P+'globe.png',w,w)
# ───── 6章
def hazard(t,e,D):
    im=dark();x=600;cable(im,x,60,970,5,1,False);g=globesp_(900);put(im,g,x-g.width/2,970+450-g.height/2)
    B=[(800,940,'雷と風','大気圏',(120,170,220),e(3)),(600,760,'宇宙ごみ','低軌道',(200,206,212),e(4)),(340,560,'放射線','放射線帯',(170,130,220),e(5)),(90,940,'熱','クライマー自身',RD,e(7))]
    for y0,y1,s,sub,c,q in B:
        a=ap(t,q-.1)
        if s!='熱':rect(im,(180,y0,1020,y1),c,a*.26,6);y=(y0+y1)/2;text(im,s,1080,y-4,92,c,a,'l',w=900);text(im,sub,1086+tw(s,92,900)+20,y+18,38,MU,a,'l',w=600)
        else:
            rect(im,(x-26,430,x+26,520),RD,a,8);circ(im,x,475,90,RD,a*.25);circ(im,x,475,150,RD,a*.12);text(im,'熱',1080,210,110,RD,a,'l',w=900);text(im,'クライマー自身が出す',1086+tw('熱',110,900)+20,236,38,MU,a,'l',w=600)
    src(im,'模式図・縮尺は実際と異なる');return im
def calendar(t,e,D):
    im=dark();S=66;x0,y0=150,190;u=ss(e(1)-.2,e(5)+.6,t);n=int(100*u)
    for k in range(100):
        r,c=divmod(k,10);x,y=x0+c*S*1.18,y0+r*S*1.18;a=1 if k<n else .28;h10=k%10==9;h100=k==99;col=(70,88,106)
        if h10 and k<n:col=AC
        if h100 and k<n:col=RD
        rect(im,(x,y,x+S,y+S),col,a,6)
    text(im,'糸にぶつかる頻度',1050,540,84,FG,ap(t,.2)*(1-ss(e(1)-.3,e(1),t)),'l',w=800);a=ap(t,e(2)-.1);text(im,'10日に一度',1050,330,104,AC,a,'l',w=900);text(im,'10cm以下のもの',1054,430,46,FG,a,'l',w=600);b=ap(t,e(4)-.1);text(im,'100日に一度',1050,650,104,RD,b,'l',w=900);text(im,'10cmより大きなもの',1054,750,46,FG,b,'l',w=600);text(im,'公式資料内の試算（2021年）',1054,900,32,MU,1,'l',w=500);src(im,'100日間のカレンダー');return im
def rad(t,e,D):
    im=dark();head(im,'放射線',t,e(2)-.3,170);x0,w,y=230,146,430
    for k in range(10):
        q=e(2)+k*.1 if k<7 else e(3)+(k-7)*.12;a=ap(t,q);c=(84,112,140) if k<7 else (124,96,160);rect(im,(x0+k*w+5,y,x0+(k+1)*w-5,y+150),c,a,8);text(im,f'{k+1}',x0+(k+.5)*w,y+76,64,FG,a,w=800)
    text(im,'移動 7日',x0+3.5*w,y-60,60,FG,ap(t,e(2)),w=800);text(im,'滞在 3日',x0+8.5*w,y-60,60,FG,ap(t,e(3)),w=800);b=ap(t,e(5)-.1 if D>8 else e(4));text(im,'10日間の被ばくを',480,790,56,MU,ap(t,e(4)),w=600);num(im,'10','ミリシーベルト以下に',1190,790,150,AC,b);src(im,'公式資料内の試算（2021年）で置かれた条件');return im
def shield(t,e,D):
    im=dark();cx,cy=470,540;u=out(e(0)+.2,e(2)+.2,t);circ(im,cx,cy,190+70*u,(150,160,170),1);circ(im,cx,cy,190,(24,34,46));body(im,cx-10,cy+16,88)
    text(im,'アルミの壁',cx,880,48,MU,1,w=600);num(im,'18','トン',1300,310,230,AC,ap(t,e(2)-.1));a=ap(t,e(3)-.1);x0,x1=900,1700;rect(im,(x0,560,x1,690),(84,104,124),a,6);v=out(e(4)-.1,e(4)+.7,t);xx=x1-(x1-x0)*18/70*v;rect(im,(xx,560,x1,690),RD,a*ap(t,e(4)-.1),6);text(im,'積み荷 70トン',x0+300,626,60,FG,a,w=800);text(im,'4分の1が消える',1300,790,76,RD,ap(t,e(4)),w=900);src(im,'公式資料内の試算（2021年）｜割合は本作の計算');return im
def magnet(t,e,D):
    im=dark();cx,cy=470,540;a=ap(t,.1)
    for k in range(5):
        for s in(1,-1):
            rx,ry=150+k*62,230+k*50;pts=[(cx+s*(rx*math.sin(th)*1.0),cy-ry*math.cos(th)*(.55+.45*math.sin(th))) for th in [math.pi*j/50 for j in range(51)]];p=(t*.35+k*.13)%1;poly(im,pts,CY,a*(.75-.12*k),3);j=int(50*p);circ(im,*pts[j],7,FG,a*(.9-.15*k))
    rect(im,(cx-62,cy-120,cx+62,cy+120),(120,136,150),1,26);body(im,cx-5,cy+14,68);b=ap(t,e(1)-.1);num(im,'1.12','ギガワット',1370,430,190,AC,b);text(im,'大型の原子炉 およそ1基分',1330,650,64,FG,ap(t,e(2)),w=800);src(im,'公式資料内の試算（2021年）｜電磁シールドに必要な電力');return im
def heat(t,e,D):
    im=dark();y0=900;Hh=590;head(im,'昇る機械が出す熱と、逃がせる熱',t,e(1)+.2,84);u=out(e(2)-.3,e(2)+.9,t);rect(im,(420,y0-Hh*u,720,y0),RD,1,4);seg(im,(300,y0),(1680,y0),LN,1,3);text(im,'出る熱',570,960,50,FG,1,w=700);num(im,'8.6','MW',570,y0-Hh*u-90 if u>.2 else y0-200,130,FG,ap(t,e(2)-.1))
    b=ap(t,e(4)-.2);h=Hh*.073/8.6;rect(im,(1100,y0-h,1400,y0),CY,b);text(im,'自然に逃げる熱',1250,960,50,FG,b,w=700);num(im,'73','kW',1250,y0-110,130,CY,b);a=ap(t,e(5));text(im,'100分の1 未満',1250,480,110,AC,a,w=900);src(im,'第三者試算（2026年）｜同じ尺度の棒');return im
def blank(t,e,D):
    im=dark();head(im,'設計に欠かせない数字',t,e(1)-.3);a=[ap(t,e(1)-.1),ap(t,e(2)-.1),ap(t,e(3)-.1)]
    for k,s in enumerate(('設計に使う風の強さ','疲労の基準','腐食の寿命')):
        y=310+k*210;text(im,s,300,y,72,FG,a[k],'l',w=800);rect(im,(1120,y-68,1640,y+68),(120,140,158),a[k],8,3);b=ap(t,e(5)-.1+.0*k);text(im,'記載なし',1380,y,64,RD,b,w=800);seg(im,(300,y+104),(1640,y+104),LN,a[k]*.6,1.5)
    return im
# ───── 7章
def laws(t,e,D):
    im=dark();L=[(720,1080,(26,62,86),'海','国連海洋法条約',e(4),e(5)),(380,720,(58,98,128),'空','シカゴ条約',e(6),e(7)),(0,380,(16,21,36),'宇宙','宇宙条約',e(8),e(9))]
    for k,(y0,y1,c,s,l,q,q2) in enumerate(L):
        a=ap(t,e(k+1)-.1);rect(im,(0,y0,W,y1),c,a);y=(y0+y1)/2;hi=ap(t,q-.1);text(im,s,430,y,120,FG,a*(.55+.45*hi if t<e(10) else 1),w=900);text(im,l,1080,y,92,AC,ap(t,q2-.15),'l',w=900)
    cable(im,860,0,880,5,1,False);p=scaled(P+'port.png',300,83);put(im,p,860-148,868);a=ap(t,e(10));rect(im,(836,60,884,900),AC,a*.28,20);return im
@functools.lru_cache(None)
def _wm():
    S=2200;m=img(P+'map.png').convert('L').resize((S,S//2),Image.LANCZOS);x0=(S-W)//2;o=np.asarray(m.crop((x0,10,x0+W,10+H))).astype(np.float32)[...,None]/255;o[1054:]=1;c=np.array([28,48,64])*(1-o)+np.array([74,92,104])*o+np.random.default_rng(3).normal(0,1,(H,W))[...,None];return Image.fromarray(np.clip(c,0,255).astype('uint8'))
def worldmap(t,e,D):
    im=_wm().copy();seg(im,(0,540),(W,540),(200,222,230),.8,2,1,22);text(im,'赤道',110,500,38,(214,226,232),1,'m',w=600);r=(t*60)%90
    circ(im,1080,540,14,AC);circ(im,1080,540,14+r,AC,1-r/90,3);shade(im,'b',.8);a=ap(t,e(2)-.1);text(im,'どの法律で扱うか',960,800,60,MU,ap(t,e(1)-.2),w=700,shadow=1.2);text(im,'決まっていない',960,920,130,FG,a,w=900,shadow=1.3);src(im,'位置は概念を示すもので、建設地ではない');return im
def nodes(t,e,D):
    im=dark();cx,cy=960,470;u=ss(-.2,e(1)+.6,t);R=290;circ(im,cx,cy,60,(120,140,158) if u<.5 else AC);n=10;P_=[(cx+R*1.5*math.cos(2*math.pi*k/n+.05*t),cy+R*math.sin(2*math.pi*k/n+.05*t)) for k in range(n)]
    for k,p in enumerate(P_):
        a=ap(u,k*.06,.3) if u>0 else 0;seg(im,(cx,cy),p,LN,a,2);seg(im,p,P_[(k+1)%n],LN,a*ss(.6,1,u),2);circ(im,*p,34,(150,168,184),a)
    text(im,'国際的な機関・条約の改正',cx,920,84,FG,ap(t,e(1)-.2),w=900);text(im,'必要だという指摘',cx,1010,44,MU,ap(t,e(2)),w=600);return im
def cost(t,e,D):
    im=dark();head(im,'建設費は、いくらか',t,e(4)-.4);text(im,'建設費（試算）',300,170,56,MU,ap(t,e(4)-.2),'l',w=600)
    for k,(s,l,q) in enumerate((('10兆円','2018年の発言',e(4)),('10兆6,600億円','2018年の資料（二次引用）',e(6)),('1,000億ドル','海外での換算',e(8)))):
        a=ap(t,q-.1);y=330+k*200;text(im,s,300,y,130,FG if k<2 else AC,a,'l',w=900);text(im,l,1290,y+20,44,MU,a,'l',w=600);seg(im,(300,y+92),(1700,y+92),LN,a*.7,1.5)
    text(im,'どれも、確定した数字ではない',960,960,58,RD,ap(t,e(10)-.2),w=800);return im
def _tok(im,t,items,y):
    for s,l,x,q,c in items:a=ap(t,q-.1);text(im,s,x,y,110,c,a,w=900);text(im,l,x,y+96,38,MU,a,w=600)
def demand(t,e,D,st=0):
    im=dark();head(im,'安さが成り立つ条件',t,e(4)-.4);_tok(im,t,[('100億ドル','建設費（仮定）',420,e(4),FG),('20年','で返す',960,e(6),FG),('100ドル','1kg あたり',1480,e(7),FG)],330)
    text(im,'÷',770,330,90,MU,ap(t,e(6)),w=600);text(im,'÷',1170,330,90,MU,ap(t,e(7)),w=600);text(im,'1,000億ドルの10分の1',420,520,40,AC,ap(t,e(5)),w=700);q=e(8)-.1;arrow(im,(960,520),(960,630),MU,ap(t,q),6,1,28);num(im,'5,000','トン／年',960,770,250,AC,ap(t,q+.1));text(im,'毎年、運び続ける量',960,950,50,FG,ap(t,e(9)-.1),w=700);src(im,'第三者試算（2026年）｜建設費の返済分だけの計算');return im
def demand2(t,e,D):
    im=dark();head(im,'1,000億ドルのままなら',t,e(1)-.4);x=560;U=1040/50000
    for y,s,v,l,q,c in((340,'必要な量',50000,'5万トン',e(1),AC),(640,'運べる量',10220,'約1万トン',e(6),CY)):
        a=ap(t,q-.2);w=v*U*out(q-.1,q+.8,t);text(im,s,x-50,y,64,FG,a,'r',w=800);rect(im,(x,y-70,x+w,y+70),c,a,5);text(im,l,x+w-30 if v>2e4 else x+w+30,y,92,(24,28,34) if v>2e4 else FG,ap(t,q+.3),'r' if v>2e4 else 'l',w=900)
    a=ap(t,e(3)-.1);text(im,'70トン × 約146便',x,790,56,MU,a,'l',w=700);text(im,'1本では、5分の1',960,930,84,RD,ap(t,D-1.9),w=900);src(im,'建設費1,000億ドル・20年・100ドル/kg とした場合の年間量｜本作の計算');return im
def missing(t,e,D):
    im=dark();head(im,'この計算の外にあるもの',t,e(2)-.35)
    for k,(s,q) in enumerate((('金利',e(2)),('保守',e(3)),('電気代',e(4)))):
        x=430+k*530;a=ap(t,q-.1);rect(im,(x-210,340,x+210,620),(120,140,158),a,14,3);text(im,s,x,480,110,FG,a,w=900);b=ap(t,e(5)-.1+k*.08);text(im,'未算入',x,720,60,RD,b,w=900)
    src(im,'第三者試算（2026年）に含まれていないもの');return im
# ───── 8章
def cond(t,e,D,k=0):
    import live
    im=[lambda:live.spool(t,e,D,off=10),lambda:live.climb(t,e,D,v='mid',off=10,x=1400),lambda:live.sea(t,e,D,port=1,off=40),lambda:live.stn(t,e,D,z=1.0,z1=1.1,x=1400)][k]()
    im=fade(im,.18,(8,12,20));shade(im,'l',.86);S=('材料','安全','制度','需要')[k];L=(('切れ目のない糸を作り','宇宙で傷ませない'),('ごみ・放射線・熱・雷から','動く機械を守る'),('建設と責任の分担を','国を越えて合意する'),('毎年、数千〜数万トンを','運び続ける理由がある'))[k]
    a=ap(t,.1);text(im,f'{k+1}',130,330,90,AC,a,'l',w=900);text(im,S,126,490,190,FG,a,'l',w=900,shadow=1);text(im,L[0],134,680,58,FG,ap(t,e(1)),'l',w=700,shadow=1);text(im,L[1],134,765,58,FG,ap(t,e((3,5,3,3)[k])-.1),'l',w=700,shadow=1)
    for j in range(4):rect(im,(134+j*70,900,190+j*70,910),AC if j<=k else (90,104,118),1,4)
    return im
def link(t,e,D):
    im=dark();P4={'材料':(470,330),'費用':(1450,330),'需要':(1450,760),'制度・安全':(470,760)};A={'材料':e(3)-.1,'費用':e(5)-.1,'需要':e(7)-.1,'制度・安全':e(8)-.1}
    for a,b,q,l in(('材料','費用',e(4),'太くなり、膨らむ'),('費用','需要',e(6)+.1,'足りなくなる')):
        pa,pb=P4[a],P4[b];dx,dy=pb[0]-pa[0],pb[1]-pa[1];L=math.hypot(dx,dy);m0,m1=(230 if dx else 110),(250 if dx else 130);arrow(im,(pa[0]+dx/L*m0,pa[1]+dy/L*m0),(pb[0]-dx/L*m1,pb[1]-dy/L*m1),AC,ap(t,q-.2),7,out(q-.1,q+.8,t),30);text(im,l,(pa[0]+pb[0])/2+(0 if dx else 190),(pa[1]+pb[1])/2-(50 if dx else 0),44,MU,ap(t,q+.3),w=600)
    z=ap(t,e(8))
    for a,b in(('需要','制度・安全'),('制度・安全','材料')):
        pa,pb=P4[a],P4[b];seg(im,pa,pb,AC,z*.8,4,1,20)
    for s,(x,y) in P4.items():a=max(.22,ap(t,A[s]));w=230;rect(im,(x-w,y-92,x+w,y+92),(24,34,46),1,14);rect(im,(x-w,y-92,x+w,y+92),AC if a>.5 else LN,a,14,3);text(im,s,x,y,92 if len(s)<4 else 72,FG,a,w=900)
    text(im,'四つは、つながっている',960,545,58,FG,z,w=800);return im
globals()['float']=float_
