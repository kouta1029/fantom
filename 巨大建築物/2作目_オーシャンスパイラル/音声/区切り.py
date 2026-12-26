# 句読点で区切った各部分の開始秒(WAVの先頭の無音を除いた時刻)。VOICEVOXのモーラと間の長さから計算し、音の谷と照らして確かめる
import importlib,json,wave,numpy as np
v=importlib.import_module('声を作る');o={};bad=[];gap=[]
for k,s in v.L:
    q,n,e=v.query(k,s);assert n==e,k
    if k=='6-8':print(q['kana'])
    w=wave.open(k+'.wav');r=w.getframerate();a=np.abs(np.frombuffer(w.readframes(w.getnframes()),'<i2'))/32768;lead=np.nonzero(a>.004)[0][0]/r;t=.1;st=[0.]
    for p in q['accent_phrases']:
        t+=sum((m['consonant_length'] or 0)+m['vowel_length'] for m in p['moras']+([p['pause_mora']] if p['pause_mora'] else []))/v.SP
        if p['pause_mora']:
            st.append(round(t-lead,2));g=a[int((t-.12)*r):int((t-.04)*r)]
            if g.max()>.03:bad.append((k,round(t,2),round(float(g.max()),3)))
    gap.append(abs(t+.1-len(a)/r));o[k]=st
json.dump(o,open('区切り.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
print(len(o),'全長とのずれ最大',round(max(gap),3),'間に音が残る所',bad);print(' '.join(k+':'+','.join(f'{x:g}' if x==0 else f'{x:.2f}' for x in st) for k,st in o.items()))
