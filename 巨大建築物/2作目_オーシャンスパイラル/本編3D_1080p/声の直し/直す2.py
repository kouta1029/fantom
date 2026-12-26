# 使い方: python 直す2.py   読みの記号(kana)のアクセントだけを直して、同じ声・同じ速さで作り直す。音声フォルダは読むだけ
import importlib,json,os,re,sys,wave
import numpy as np
H=os.path.dirname(os.path.abspath(__file__))+os.sep; A=os.path.abspath(os.path.join(H,'..','..','音声')); os.chdir(A); sys.path.insert(0,A); sys.dont_write_bytecode=True
v=importlib.import_module('声を作る'); L=dict(v.L); T=json.load(open(H+'直し表.json',encoding='utf8')); O={}
def measure(p,ap):
    """区切り.py と同じ計算: 句ごとの開始秒と、前後の無音を除いた長さ"""
    w=wave.open(p); r=w.getframerate(); a=np.abs(np.frombuffer(w.readframes(w.getnframes()),'<i2'))/32768; i=np.nonzero(a>.004)[0]; lead=i[0]/r; t=.1; st=[0.]
    for x in ap:
        t+=sum((m['consonant_length'] or 0)+m['vowel_length'] for m in x['moras']+([x['pause_mora']] if x['pause_mora'] else []))/v.SP
        if x['pause_mora']: st.append(round(t-lead,2))
    return st,round((i[-1]-i[0])/r,2),round(abs(t+.1-len(a)/r),3),round(float(a.max()),3)
for k,rep in T.items():
    s=L[k]; q,n,e=v.query(k,s); old=kana=q['kana']; bad=[a for a,b in rep if kana.count(a)!=1]
    if bad: print('★',k,'見つからない',bad,kana); continue
    for a,b in rep: kana=kana.replace(a,b)
    ap=json.loads(v.post('/accent_phrases',{'text':kana,'speaker':13,'is_kana':'true'})); c=[len(x) for x in re.split('(?<=[、。])',s) if x]; n=0
    for a in ap:
        if a['pause_mora']: a['pause_mora']['vowel_length']=(.2 if n<len(c) and c[n]<14 and s[sum(c[:n+1])-1]=='、' else .28)*v.SP; n+=1
    if n!=len(c)-1: print('★',k,'間の数がちがう',n,len(c)-1); continue
    q['accent_phrases']=ap; f=H+k+'.wav'; open(f+'.tmp','wb').write(v.post('/synthesis',{'speaker':13},q)); os.replace(f+'.tmp',f)
    st,ln,gap,pk=measure(f,ap); O[k]=dict(kana=kana,starts=st,length=ln); print(k,'長さ',ln,'計算とのずれ',gap,'最大',pk,'開始',st,flush=True)
json.dump(O,open(H+'直し結果.json','w',encoding='utf8'),ensure_ascii=False,indent=0); print('できた行',len(O),'/',len(T))
