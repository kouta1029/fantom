# 使い方: 音声フォルダをカレントにして実行。読み一覧と 4-6 の作り直し(音声フォルダには書かない)
import sys,os,json,wave
sys.dont_write_bytecode=True
O=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.getcwd())
import importlib,numpy as np
v=importlib.import_module('声を作る')
def rd(f):
    w=wave.open(f);r=w.getframerate();a=np.abs(np.frombuffer(w.readframes(w.getnframes()),'<i2'))/32768;i=np.nonzero(a>.004)[0];return r,a,i[0]/r,round(float((i[-1]-i[0])/r),2)
print('version',v.urllib.request.urlopen(v.B+'/version',timeout=10).read().decode())
out=[];old=None
for k,s in v.L:
    q,n,e=v.query(k,s);out.append(f"{k}|{s}|{q['kana']}")
    if n!=e:print('間の数が違う',k,n,e)
    if k=='4-6':old=q['kana']
open(os.path.join(O,'読み一覧.txt'),'w',encoding='utf8').write('\n'.join(out)+'\n');print('読み一覧',len(out),'行');print('前の読み',old)
for s in ['燃料は要りません。しかも海の温度差は、夜も消えません。','燃料わ要りません。しかも海の温度差は、夜も消えません。']:
    q,n,e=v.query('4-6',s);h=q['kana'].replace("'",'').replace('/','').replace('_','');print(s,q['kana'],n,e)
    if h.startswith(('ネンリョオワイリマセン','ネンリョウワイリマセン')) and n==e:break
else:sys.exit('読みが直らない')
f=os.path.join(O,'4-6.wav');open(f,'wb').write(v.post('/synthesis',{'speaker':13},q))
r,a,lead,ln=rd(f);t=.1;st=[0.];g=[]
for p in q['accent_phrases']:
    t+=sum((m['consonant_length'] or 0)+m['vowel_length'] for m in p['moras']+([p['pause_mora']] if p['pause_mora'] else []))/v.SP
    if p['pause_mora']:st.append(round(float(t-lead),2));g.append(round(float(a[int((t-.12)*r):int((t-.04)*r)].max()),3))
json.dump({'kana':q['kana'],'starts':st,'length':ln},open(os.path.join(O,'4-6.json'),'w',encoding='utf8'),ensure_ascii=False)
print('新',ln,'前',rd('4-6.wav')[3],'starts',st,'前starts',json.load(open('区切り.json',encoding='utf8'))['4-6'],'全長ずれ',round(abs(t+.1-len(a)/r),3),'間の音',g)