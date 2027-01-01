"""全編で1本の音。mix.py(予告編)の効果音の続きに、章の環境音と声を足す。 python3 filmmix.py 1,2.. -> film.wav"""
import sys,os,importlib
CH_=[int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '1').split(',')];os.environ['FULL']='1';OFF=48.25;mods=[];o=OFF
for c in CH_: m=importlib.import_module(f'ch{c}');mods.append((c,o,m));o+=m.END/24
FULL_=o;s=open('mix.py').read().replace('TT=edl.END/24','TT=FULL_').replace('m/bgm.npy','m/film.npy').replace("BG=np.load('m/film.npy')","BG=np.load('m/film.npy')[:,:L]")
i=s.index("k=int(1.3*SR);q=");S2_=s[i:];exec(s[:i])
def nl(n,lo,hi,seed=0): return ns(n,lo,hi)
def amb(a,e,lo,hi,g,p=.5,fi=1.5,fo=1.5,mv=.35,w=.23):
    """続く環境音。前の絵へ先にもれ、次の絵へ残る"""
    n=int((e-a)*SR);q=np.arange(n)/SR;v=np.clip(q/fi,0,1)*np.clip((e-a-q)/fo,0,1);v=v*v*(3-2*v);put(ns(n,lo,hi)*(1-mv+mv*np.sin(q*w*6.283+a)*np.sin(q*w*2.7+1))*v,a,g,p)
def bird(f=3200,k=3):
    y=[]
    for j in range(k): d=r.uniform(.07,.16);n=int(d*SR);q=np.arange(n)/n;F_=f*(1+.22*np.sin(q*3.1+r.uniform(0,3))+.05*np.sin(q*50));y+= [np.sin(6.283*np.cumsum(F_)/SR)*np.sin(q*np.pi)**1.5*r.uniform(.5,1),np.zeros(int(r.uniform(.03,.16)*SR))]
    return np.concatenate(y)*.5
def uguisu():
    n1=int(.75*SR);q=np.arange(n1)/n1;a=np.sin(6.283*1950*np.arange(n1)/SR)*np.sin(q*np.pi)**.6*np.linspace(.2,1,n1);y=[a]
    for f0,f1,d in((3300,2500,.09),(2400,3900,.16),(3600,2300,.20)): n=int(d*SR);q=np.arange(n)/n;y.append(np.sin(6.283*np.cumsum(f0+(f1-f0)*q)/SR)*np.sin(q*np.pi)**.7)
    return np.concatenate(y)*.5
def leafstep(): n=int(.34*SR);q=np.arange(n)/SR;x=ns(n,1500,8000)*(r.random(n)**6*5)*np.exp(-q*11)*np.minimum(1,q*90)*.5+ns(n,60,260)*np.exp(-q*26)*.5;return x
def brush(d=.5): n=int(d*SR);q=np.arange(n)/n;return ns(n,1800,9000)*np.sin(q*np.pi)**1.4*(.7+.3*r.random(n))
def crumb(): n=int(.10*SR);q=np.arange(n)/SR;return ns(n,1400,7000)*np.exp(-q*r.uniform(50,120))
for c,o,m in mods:
    S0={p['id']:o+p['f0']/24 for p in m.P};E0={p['id']:o+(p['f0']+p['n'])/24 for p in m.P};m.sfx(globals(),S0,E0,o)
    for p in m.P:
        for q_ in p['tx']: put(thump(.6,58),o+(p['f0']+q_[1])/24,-24)
s2=S2_;VO="for s in edl.S:\n    w=wave.open(f\"v/{s['id']}.wav\")";assert VO in s2
s2=s2.replace(VO,"VL=[(f\"v/{s['id']}.wav\",s['f0']/24+.06) for s in edl.S]+[(f\"v/hon/{p['id']}.wav\",o+p['v']) for c,o,m in mods for p in m.P if p['v'] is not None]\nfor fn,at in VL:\n    w=wave.open(fn)").replace("a=s['f0']/24+.06;","a=at;")
j=s2.index("for (a,b),l in zip(S,edl.S)");k_=s2.index("print('最大'");s2=s2[:j]+s2[k_:].replace("'mix.wav'","'film.wav'")
s2=s2.replace("e=int((TT-(0. if FULL else .35))*SR);M[:,e:]*=np.linspace(1,0,L-e)**1.5;","M[:,-2400:]*=np.linspace(1,0,2400);")
exec(s2)
for a in np.arange(0,TT,8): i=int(a*SR);print(round(a),db(vo[i:i+8*SR]),db(BM[:,i:i+8*SR]),db(FXm[:,i:i+8*SR]),end=' | ')
