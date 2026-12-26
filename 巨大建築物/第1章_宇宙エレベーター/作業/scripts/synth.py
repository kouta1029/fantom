import json,sys,wave
sys.path.insert(0,'作業/scripts')
from tts import post,T
SP=1.05
# 句(句点・読点で区切った番号)の直後に置く間[秒]、頭の間、尻の間
P={'03':({0:.85,1:.45,2:.3,3:.25,4:.55},.5,1.2),
'04':({0:.3,1:.35,2:.55},.4,1.0),
'05':({0:.3,1:1.0,2:.35,3:.35,4:.35,5:.4},.5,1.0),
'06':({0:.25,1:.3,2:.6,3:.3,4:.3},.5,1.0),
'07':({0:.7,1:.55},.4,1.2),
'08':({0:.3,1:1.0,2:.3,3:.3},.4,1.1),
'09':({0:.25,1:.3,2:.65,3:.4,4:.4,5:.4,6:.4,7:.35},.4,1.3),
'10':({0:.25,1:.3,2:1.0,3:.3,4:.3},.6,1.9)}
out={}
for k,(pz,lead,tail) in P.items():
    q=json.load(open(f'作業/audio/q{k}.json',encoding='utf8'))
    q['speedScale']=SP;q['prePhonemeLength']=.1*SP;q['postPhonemeLength']=.1*SP;q['outputSamplingRate']=24000
    n=0
    for a in q['accent_phrases']:
        if a['pause_mora']:
            if n in pz:a['pause_mora']['vowel_length']=pz[n]*SP
            n+=1
    w=post('/synthesis',{'speaker':13},q);open(f'作業/audio/n{k}.wav','wb').write(w)
    f=wave.open(f'作業/audio/n{k}.wav');d=f.getnframes()/f.getframerate()
    t=lead+.1;ev=[]
    for a in q['accent_phrases']:
        ev.append((round(t,2),''.join(m['text'] for m in a['moras'])))
        t+=sum((m['consonant_length'] or 0)+m['vowel_length'] for m in a['moras']+([a['pause_mora']] if a['pause_mora'] else []))/SP
    out[k]=dict(lead=lead,dur=round(lead+d+tail,2),voice=round(d,2),end=round(t,2),ev=ev)
    print(k,out[k]['dur'],round(d,2),n,' '.join(f'{x}{y}' for x,y in ev))
json.dump(out,open('作業/audio/timing.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(sum(o['dur'] for o in out.values())+14+14.35)
