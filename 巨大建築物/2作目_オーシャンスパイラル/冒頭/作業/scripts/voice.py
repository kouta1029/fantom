import json,urllib.request,urllib.parse,wave
B='http://127.0.0.1:50021';SP=1.06
def post(p,q,body=None):
    r=urllib.request.Request(B+p+'?'+urllib.parse.urlencode(q),data=(json.dumps(body).encode() if body is not None else b''),headers={'Content-Type':'application/json'});return urllib.request.urlopen(r,timeout=100).read()
N={'0-2':['ここに、','街をつなげようとした人たちがいます。'],'0-3a':['深海都市、','オーシャンスパイラル。'],'0-3b':['ところが、','設計図の街は、','海面のすぐ下に浮かんでいます。'],'0-3c':['なぜ、','底に沈めないのでしょうか。']}
o={}
for k,cl in N.items():
    q=json.loads(post('/audio_query',{'text':''.join(cl).replace('深海都市','しんかいとし'),'speaker':13}));q.update(speedScale=SP,prePhonemeLength=.1*SP,postPhonemeLength=.1*SP,outputSamplingRate=24000);n=0
    for a in q['accent_phrases']:
        if a['pause_mora']:a['pause_mora']['vowel_length']=(.2 if len(cl[n])<14 else .28)*SP;n+=1
    f=f'../素材/n{k}.wav';open(f,'wb').write(post('/synthesis',{'speaker':13},q));w=wave.open(f);d=w.getnframes()/w.getframerate();t=.1;st=[t]
    for a in q['accent_phrases']:
        t+=sum((m['consonant_length'] or 0)+m['vowel_length'] for m in a['moras']+([a['pause_mora']] if a['pause_mora'] else []))/SP
        if a['pause_mora']:st.append(t)
    o[k]=dict(dur=d,end=t,st=[round(x,3) for x in st],cl=cl,kana=q['kana']);print(k,round(d,2),o[k]['st'],q['kana'])
json.dump(o,open('voice.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
