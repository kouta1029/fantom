# 使い方: python 声を作る.py yomi | make   冒頭と同じ青山龍星(13)、話速1.06。読みは 直し で置き換えてから渡す
import json,urllib.request,urllib.parse,wave,sys,os,shutil,time,re
import numpy as np
B='http://127.0.0.1:50021';SP=1.06
def post(p,q,body=None):
    r=urllib.request.Request(B+p+'?'+urllib.parse.urlencode(q),data=(json.dumps(body).encode() if body is not None else b''),headers={'Content-Type':'application/json'});return urllib.request.urlopen(r,timeout=100).read()
L=[l.strip().split('|') for l in open('原稿.txt',encoding='utf8') if l.strip()]
R=json.load(open('直し.json',encoding='utf8')) if os.path.exists('直し.json') else {}
def guard():                             # 冒頭の書き出しを遅らせない: 空きメモリ4GB未満、または2コマ続けて2割以上遅ければ止まる
    import ctypes
    class S(ctypes.Structure):_fields_=[('n',ctypes.c_ulong),('l',ctypes.c_ulong)]+[(c,ctypes.c_ulonglong) for c in'abcdefg']
    m=S();m.n=ctypes.sizeof(S);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));f=m.b/2**30
    t=[float(l.split()[2]) for l in open('../冒頭/作業/render_film.log',encoding='utf8',errors='ignore') if l.startswith('FRAME')][-2:]
    return f'空きメモリ {f:.1f}GB' if f<4 else f'1コマ {t}' if min(t)>33*1.2 else None
def yomi(k,s):
    for a,b in list(R.get('全体',{}).items())+list(R.get(k,{}).items()):s=s.replace(a,b)
    return re.sub('球(?!体)','キュウ',s)      # 球体はそのまま、球だけキュウと読ませる
def query(k,s):
    q=json.loads(post('/audio_query',{'text':yomi(k,s),'speaker':13}));q.update(speedScale=SP,prePhonemeLength=.1*SP,postPhonemeLength=.1*SP,outputSamplingRate=24000)
    c=[len(x) for x in re.split('(?<=[、。])',s) if x];n=0
    for a in q['accent_phrases']:
        if a['pause_mora']:a['pause_mora']['vowel_length']=(.2 if n<len(c) and c[n]<14 and s[sum(c[:n+1])-1]=='、' else .28)*SP;n+=1
    return q,n,len(c)-1
if __name__=='__main__':
    print('行数',len(L));m={}
    for k,s in L:
        q,n,e=query(k,s)
        if sys.argv[1]=='yomi':print(k,q['kana'].replace("'",'').replace('/','').replace('_',''),'' if n==e else f'★間{n}/{e}');continue
        f=k+'.wav'
        if os.path.exists(f):continue
        if shutil.disk_usage('C:/').free<1.55e9:print('STOP 空き容量');break
        g=guard()
        if g:print('STOP',g);break
        open(f+'.tmp','wb').write(post('/synthesis',{'speaker':13},q));os.replace(f+'.tmp',f);time.sleep(.3)
    if sys.argv[1]=='make':
        for k,_ in L:
            if not os.path.exists(k+'.wav'):continue
            w=wave.open(k+'.wav');a=np.abs(np.frombuffer(w.readframes(w.getnframes()),'<i2'))/32768;i=np.nonzero(a>.004)[0];m[k]=round((i[-1]-i[0])/w.getframerate(),2)
        json.dump(m,open('長さ.json','w',encoding='utf8'),ensure_ascii=False,indent=0);print(len(m),' '.join(f'{k}:{v:.2f}' for k,v in m.items()),'合計',round(sum(m.values()),1))
