import re,sys
S={
'県概要':('県の資料「史跡の概要」','https://www.pref.shiga.lg.jp/file/attachment/5252334.pdf'),
'県報告':('滋賀県の発掘調査成果報告会の資料（2024年3月）。宣教師の年報、フロイス『日本史』、『信長公記』の引用を含む','https://www.pref.shiga.lg.jp/file/attachment/5456533.pdf'),
'県セミナー':('滋賀県の歴史セミナー資料（2023年3月）。『信長公記』『兼見卿記』の引用を含む','https://www.pref.shiga.lg.jp/file/attachment/5391312.pdf'),
'県計画書':('滋賀県「幻の安土城」見える化基本計画（2022年3月）','https://www.pref.shiga.lg.jp/documents/2596/5311038.pdf'),
'調査概要2026':('令和8年度の発掘調査成果概要','https://www.pref.shiga.lg.jp/documents/36037/20261223094125.pdf'),
'公記巻15':('『信長公記』巻15の本文を載せたページ','https://kininaruart.com/artist/shincho/n15.html'),
'公記巻9':('『信長公記』の天主の記述を紹介した記事','https://president.jp/articles/-/113348?page=2'),
'フロイス':('フロイス『日本史』の訳を引用した記事','https://president.jp/articles/-/66652?page=1'),
'レファレンス':('国立国会図書館レファレンス協同データベース（『信長公記』巻14、フロイス『日本史』などの紹介）','https://crd.ndl.go.jp/reference/entry/index.php?page=ref_view&id=1000325771'),
'文春':('宣教師ヴァリニャーノの安土訪問の記事','https://bunshun.jp/articles/-/61402?page=4'),
'屏風報告':('滋賀県「安土山図屏風」調査研究報告書','https://www.pref.shiga.lg.jp/documents/2515/5523382.pdf'),
'高柳説':('高柳光寿の研究（1958年）を引く百科事典「明智秀満」','https://ja.wikipedia.org/wiki/%E6%98%8E%E6%99%BA%E7%A7%80%E6%BA%80'),
'百科事典':('百科事典「安土城」','https://ja.wikipedia.org/wiki/%E5%AE%89%E5%9C%9F%E5%9F%8E'),
}
own={'構成','本作の計算','本作の想像','当時の記録'}
def sec(n):
    a=len(re.sub('[、。]','',n));return max(2,round(.158*a+.175*n.count('、')+.316*n.count('。')+.61))
f=lambda t:f'{t//60}:{t%60:02d}'
chs=[];cur=None
for l in open(sys.argv[1]):
    l=l.rstrip('\n')
    if not l: continue
    if l.startswith('## '):
        h,m=l[3:].split('|');cur=dict(h=h,m=m,c=[]);chs.append(cur);continue
    n,v,x,s=l.split('|') if l.count('|')==3 else (l.split('|')[0],l.split('|')[1],'｜'.join(l.split('|')[2:-1]),l.split('|')[-1])
    assert s in S or s in own,s
    cur['c'].append((None,int(n[1:]),v,x,s) if n[0]=='-' else (n,sec(n),v,x,s))
t=0;out=[];rows=[]
for i,c in enumerate(chs):
    a=t;b=[]
    if i and c['c'][0][0]: n,d,*q=c['c'][0];c['c'][0]=(n,d+2,*q)   # 章の頭は声の前に2秒あける
    for j,(n,d,v,x,s) in enumerate(c['c'],1):
        k='T' if i==0 else str(i)
        b.append(f"### {k}-{j}　{f(t)}（約{d}秒）\n\n**{n or '（声なし）'}**\n\n{v}\n\n"+(f'文字：{x}　／　' if x else '')+f'根拠：{s}\n');t+=d
    out.append(f"## {c['h']}（{f(a)}〜{f(t)}）\n\n{c['m']}\n\n"+'\n'.join(b));rows.append((c['h'],a,t,len(c['c'])))
if __name__=='__main__':
    for r in rows: print(f(r[1]),f(r[2]),r[2]-r[1],r[3],r[0])
    alltxt=[c for ch in chs for c in ch['c']]
    print('total',f(t),len(alltxt),'max',sorted((d,n) for n,d,*_ in alltxt if n)[-6:])
    pre=open(sys.argv[2]).read(); post=open(sys.argv[3]).read()
    table='| 時間 | 章 |\n|---|---|\n'+'\n'.join(f"| {f(a)}〜{f(b)} | {h} |" for h,a,b,_ in rows)
    src='\n'.join(f'- {k}：[{a}]({u})' for k,(a,u) in S.items())
    open(sys.argv[4],'w').write(pre.replace('@TABLE@',table).replace('@TOTAL@',f(t)).replace('@N@',str(len(alltxt)))+'\n'+'\n---\n\n'.join(out)+'\n---\n\n'+post.replace('@SRC@',src))
