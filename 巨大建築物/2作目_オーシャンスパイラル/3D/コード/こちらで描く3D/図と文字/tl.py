# 時間割: ナレーションの実測から、カットと図解の長さを決める
import json,re
B='/home/claude/fig/'
dur=dict((a,float(b)) for a,b in re.findall(r'(\d-\d+b?):([\d.]+)',open(B+'dur.txt').read()))
kug={l.split(':')[0]:[float(x) for x in l.split(':')[1].split(',')] for l in open(B+'kugiri.txt').read().split()}
nar={}
for i,_,_,p,x in json.load(open('/home/claude/w/nar.json')):
    nar[i]=(p,x)
    if i=='7-12': nar['7-12b']=(0,'構想を描いた清水建設も、2022年の取材で、まずは海の上の街から、と話しています。')
# cut: (前の間, 後ろの間, {句の番号: 足す間}, [(ショットの記号, 種類, 始まりの句番号 or None, 句からのずれ)])
D={}
def cut(i,l,r,ins=None,*sh): D[i]=(l,r,ins or {},sh)
cut('1-1',2.2,1.6); cut('1-2',.6,1.0)
cut('1-3',.7,1.6,None,('a','図解',None,0),('b','図解',2,-.2))
cut('1-4',7.0,1.6,None,('a','3D',None,0),('b','図解',2,-.27))
cut('1-5',.5,1.0,None,('a','3D',None,0),('b','3D',6,-.2))
cut('1-6',.7,1.3,None,('a','3D',None,0),('b','図解',3,-.27))
cut('1-7',.6,1.1,None,('','図解',None,0)); cut('1-8',.6,1.2,None,('','図解',None,0)); cut('1-9',.8,2.6)
cut('2-1',2.0,1.6); cut('2-2',.6,1.6)
cut('2-3',.5,1.7,{3:.9},('b','図解',None,0),('a','図解',3,-.05))
cut('2-4',.5,1.3,None,('','図解',None,0)); cut('2-5',.6,1.2)
cut('2-6',.6,1.8,None,('a','3D',None,0),('b','図解',3,-.15))
cut('2-7',.5,1.1,None,('','図解',None,0))
cut('2-8',.6,1.4,None,('a','3D',None,0),('b','3D',3,-.2))
cut('2-9',.5,1.8,None,('','図解',None,0)); cut('2-10',.6,1.3); cut('2-11',1.0,2.6)
cut('3-1',2.2,1.6)
cut('3-2',.5,1.1,None,('b','3D静',None,0),('a','図解',3,-.25))
cut('3-3',.5,1.2,None,('a','図解',None,0),('b','3D静',3,-.25))
cut('3-4',.5,1.5,None,('','図解',None,0))
cut('3-5',.6,1.2,None,('a','3D',None,0),('b','3D静',4,-.2)); cut('3-6',.6,1.6)
cut('3-7',.5,1.4,None,('a','図解',None,0),('b','図解',2,-.15))
cut('3-8',.5,1.7,None,('','図解',None,0)); cut('3-9',.6,1.5); cut('3-10',.5,1.3,None,('','図解',None,0))
cut('3-11',.8,1.6); cut('3-12',.6,3.0)
cut('4-1',2.4,1.8)
cut('4-2',.5,1.6,{4:.3},('a','図解',None,0),('b','3D静',4,-.2))
cut('4-3',.6,1.2,None,('a','3D',None,0),('b','図解',5,-.25))
cut('4-4',.6,1.4,{5:.4},('a','図解',None,0),('b','3D静',5,-.2))
cut('4-5',.5,1.2,None,('a','3D静',None,0),('b','図解',2,-.25))
cut('4-6',.6,1.4); cut('4-7',.6,1.3); cut('4-8',.5,2.4); cut('4-9',.6,1.3,None,('','図解',None,0)); cut('4-10',.6,2.6)
cut('5-1',2.0,1.4,None,('a','3D',None,0),('b','図解',2,-.25))
cut('5-2',.6,1.3,None,('a','3D',None,0),('b','3D静',3,-.2)); cut('5-3',.8,1.4); cut('5-4',.6,1.1)
cut('5-5',.5,1.2,None,('','図解',None,0)); cut('5-6',.5,1.5,None,('','図解',None,0)); cut('5-7',.8,1.4)
cut('5-8',.5,1.4,None,('','図解',None,0)); cut('5-9',.8,2.8)
cut('6-1',6.0,3.0); cut('6-2',.8,1.6); cut('6-3',.8,2.0)
cut('6-4',.6,1.2,None,('','図解',None,0)); cut('6-5',.5,1.3,None,('','図解',None,0))
cut('6-6',.8,1.4); cut('6-7',.8,1.6); cut('6-8',.7,1.4)
cut('6-9',.6,2.5,{2:.6,5:1.4},('a','図解',None,0),('b','3D',2,-.1))
cut('6-10',.7,1.2,None,('a','3D',None,0),('b','図解',4,-.27))
cut('6-11',.7,1.8,{2:.5},('a','図解',None,0),('b','3D静',2,-.15))
cut('6-12',.7,2.0); cut('6-13',.6,1.3,None,('a','3D静',None,0),('b','図解',3,-.25))
cut('6-14',.8,2.5,None,('a','3D静',None,0),('b','3D静',4,-.2))
cut('7-1',1.5,10.0); cut('7-2',.7,1.2); cut('7-3',.6,1.2); cut('7-4',.5,1.3)
cut('7-5',.6,1.8,None,('','図解',None,0)); cut('7-6',.8,1.3)
cut('7-7',.5,1.0,None,('','図解',None,0)); cut('7-8',.5,1.1,None,('','図解',None,0))
cut('7-9',.6,2.0,{4:.5},('a','図解',None,0),('b','3D',4,-.15))
cut('7-10',.8,1.6,None,('a','図解',None,0),('b','図解',4,-.2))
cut('7-11',.7,1.6,None,('','図解',None,0)); cut('7-12',1.0,1.6); cut('7-12b',.6,1.6,None,('','図解',None,0))
cut('7-13',2.0,10.0,None,('a','3D',None,0),('b','3D',None,7),('c','3D',None,15))
rnd=lambda x:round(x*24)/24
T=40.0; cuts=[]; shots=[]
for i in nar:
    if i[0]=='0': continue
    l,r,ins,sh=D[i]; ks=kug[i]; add=0; at=[]
    for n,k in enumerate(ks):
        add+=ins.get(n,0); at.append(l+k+add)          # 句の始まり（カットの頭から）
    d=rnd(l+dur[i]+add+r); ph=[q for q in re.split(r'(?<=[、。])',nar[i][1]) if q]
    # 音声の切れ目
    seg=[]; a0=0; o=l; 
    for n in sorted(ins): seg.append((a0,ks[n],o)); o=o+(ks[n]-a0)+ins[n]; a0=ks[n]
    seg.append((a0,dur[i],o))
    cuts.append(dict(id=i,t=rnd(T),d=d,at=[round(x,2) for x in at],ph=ph,seg=[[round(v,3) for v in s] for s in seg],end=round(l+dur[i]+add,2),plan=nar[i][0]))
    sh=sh or (('','3D',None,0),); st=[rnd(o if p is None else at[p]+o) for _,_,p,o in sh]+[d]
    for n,(m,k,p,o) in enumerate(sh): shots.append(dict(id=i+m,cut=i,kind=k,t=rnd(T+st[n]),o=st[n],d=rnd(st[n+1]-st[n])))
    T+=d
json.dump(dict(cuts=cuts,shots=shots,total=rnd(T)),open(B+'timeline.json','w'),ensure_ascii=False,indent=0)
if __name__=='__main__':
    m=lambda t:f"{int(t//60)}:{t%60:04.1f}"
    print('total',m(T),'  図解',sum(s['d'] for s in shots if s['kind']=='図解'),'3D',sum(s['d'] for s in shots if s['kind']=='3D'))
    C={c['id']:c for c in cuts}
    for s in shots:
        if s['kind']!='図解': continue
        c=C[s['cut']]; w=[f"{a-s['o']:.2f}{p}" for a,p in zip(c['at'],c['ph']) if -0.3<=a-s['o']<s['d']]
        print(s['id'],m(s['t']),'d',s['d'],' '.join(w),'｜終',round(c['end']-s['o'],2))
