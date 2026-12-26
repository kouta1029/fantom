import json,sys,wave,re,urllib.request,urllib.parse,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'scripts')
from script import C
B='http://127.0.0.1:50021';SP=1.06
def post(p,q,body=None):
    r=urllib.request.Request(B+p+'?'+urllib.parse.urlencode(q),data=(json.dumps(body).encode() if body is not None else b''),headers={'Content-Type':'application/json'})
    return urllib.request.urlopen(r,timeout=300).read()
R=[(',',''),('STARS-Me2','スターズエムイーツー'),('蓬莱','ほうらい'),('CNT','シーエヌティー'),('きぼう','キボウ')]
try:from yomi import Y
except ImportError:Y=[]
def go(c):
    s=c['n']
    for a,b in R+Y:s=s.replace(a,b)
    cl=re.findall('[^、。]+[、。]',c['n'])
    q=json.loads(post('/audio_query',{'text':s,'speaker':13}))
    np=sum(1 for a in q['accent_phrases'] if a['pause_mora'])
    assert np in(len(cl)-1,len(cl)),(c['id'],np,len(cl),q['kana'])
    q.update(speedScale=SP,prePhonemeLength=.1*SP,postPhonemeLength=.1*SP,outputSamplingRate=24000)
    n=0
    for a in q['accent_phrases']:
        if a['pause_mora']:
            e=cl[n][-1];L=len(cl[n]);a['pause_mora']['vowel_length']=(.62 if e=='。' else (.2 if L<14 else .28))*SP
            if c.get('pz',{}).get(n):a['pause_mora']['vowel_length']=c['pz'][n]*SP
            n+=1
    f=f"audio/n{c['id']}.wav";open(f,'wb').write(post('/synthesis',{'speaker':13},q));w=wave.open(f);d=w.getnframes()/w.getframerate()
    lead,tail=.35,.65;t=lead+.1;st=[t]
    for a in q['accent_phrases']:
        t+=sum((m['consonant_length'] or 0)+m['vowel_length'] for m in a['moras']+([a['pause_mora']] if a['pause_mora'] else []))/SP
        if a['pause_mora']:st.append(t)
    ends=c['id'] in LAST;first=c['id'].endswith('-1') 
    if first:lead+=1.0;st=[x+1.0 for x in st];t+=1.0      # 章題を読ませる
    if ends:tail+=.8
    if c['id']=='8-9':tail+=4.5
    return c['id'],dict(lead=lead,dur=round((lead+d+tail)*24)/24,end=t,st=[round(x,3) for x in st[:len(cl)]],cl=cl,kana=q['kana'])
ids=[c['id'] for c in C];LAST={a for a,b in zip(ids,ids[1:]) if a[0]!=b[0]}
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:S=[c for c in C if c['n'] and (len(sys.argv)<2 or c['id'] in sys.argv[1:])];o=dict(ex.map(go,S))
    o={**json.load(open('audio/timing.json',encoding='utf8')),**o};o={c['id']:o[c['id']] for c in C}
    json.dump(o,open('audio/timing.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    for c in S:print(c['id'],round(o[c['id']]['dur'],1),o[c['id']]['kana'].replace("'",'').replace('/','').replace('_',''))
    for ch in '12345678':print(ch,round(sum(v['dur'] for k,v in o.items() if k[0]==ch),1))
    print('total',sum(v['dur'] for v in o.values())/60,len(C),sum(len(c['shots']) for c in C))
