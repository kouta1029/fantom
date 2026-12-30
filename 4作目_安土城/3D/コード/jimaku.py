"""台本の文と声のファイルから字幕(srt)と目次の時刻を作る"""
import re,wave,numpy as np,importlib,edl,sys
O=sys.argv[1];T=open('/mnt/project-files/4作目_安土城/台本_15分版.md').read();TX={}
for b in re.split(r'\n### ',T)[1:]:
    k=re.match(r'(T-\d+|\d+-\d+)',b)
    m=re.findall(r'^\*\*(.+?)\*\*\s*$',b,re.M)
    if k and m: TX.setdefault(k[1],''.join(m))
V=[(s['id'],f"v/{s['id']}.wav",s['f0']/24+.06) for s in edl.S];o=48.25;CH=[]
for c in range(1,8):
    m=importlib.import_module(f'ch{c}');CH.append(o)
    V+=[(p['id'],f"v/hon/{p['id']}.wav",o+p['v']) for p in m.P if p['v'] is not None];o+=m.END/24
def soft(s):
    q=s.split('、');r=q[0];last=q[0]
    for x in q[1:]:
        r+=('' if len(last)<=6 and re.search('[はがをにでのもとへ]$',last) and len(re.split('[。、]',r)[-1])+len(x)<=17 else '、')+x;last=x
    return r
def cut(s,n=26):
    """句点で分け、長ければ読点で分ける"""
    r=[]
    for a in re.findall(r'[^。？]+[。？]?[」』]?',s):
        while len(a)>n:
            c=[i+1 for i,x in enumerate(a) if x=='、' and 4<i<len(a)-4]
            if not c: break
            i=min(c,key=lambda i:abs(i-len(a)/2));r.append(a[:i]);a=a[i:]
        r.append(a)
    return r
L=[];miss=[]
for k,fn,at in V:
    if k not in TX: miss.append(k);continue
    w=wave.open(fn);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float);x=x.reshape(-1,w.getnchannels()).mean(1);h=sr//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));on=np.where(e>200)[0];a0,a1=on[0]/100,on[-1]/100+.05
    P=cut(soft(TX[k]));orig=cut(soft(TX[k]));W=[len(re.sub('[、。？「」『』]','',p))+2.2*(p[-1] in '。？')+1.2*p.count('、') for p in P];c=np.cumsum([0]+W)/sum(W);t=[a0+(a1-a0)*u for u in c]
    q=e<200;G=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if j-i>=8 and i/100>a0 and j/100<a1: G.append((i/100,j/100))
            i=j
        i+=1
    for i in range(1,len(P)):
        g=[(abs((a+b)/2-t[i])-.6*(b-a),b) for a,b in G if abs((a+b)/2-t[i])<.9 and b>t[i-1]+.3]
        if g: t[i]=min(g)[1]-.04
    for i,p in enumerate(P): L.append([at+t[i],at+t[i+1]+(0 if i<len(P)-1 else .15),p.rstrip('、')])
for a,b in zip(L,L[1:]):
    if a[1]>b[0]-.02: a[1]=b[0]-.02
f=lambda t:f'{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t)%60:02d},{int(round(t%1*1000))%1000:03d}'
open(O+'/安土城_字幕.srt','w').write('\n'.join(f'{i+1}\n{f(a)} --> {f(b)}\n{s}\n' for i,(a,b,s) in enumerate(L)))
print('声がないか文がない',miss,'字幕',len(L),'最長',max(len(s) for *_,s in L),'最短秒',min(b-a for a,b,_ in L));print([f'{int(c//60)}:{int(c%60):02d}' for c in CH],o)
print('\n'.join(s for *_,s in L))
