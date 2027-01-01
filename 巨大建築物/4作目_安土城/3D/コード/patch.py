s=open('fire10.py').read()
s=s.replace("zs=np.array(","""
# 屋根の上へ抜けた火（軒先と棟）。画面上の線に沿って置く
def line(a,b,n,g,z):
    for i in range(n): t=(i+r.random())/n;P.append([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z,g])
ROOF=len(P);zc=min(q[2] for q in P)*1.05
line((.29,.52),(.40,.41),4,1.4,zc);line((.46,.45),(.74,.505),4,1.6,zc);line((.35,.39),(.42,.27),4,2.2,zc);line((.44,.29),(.56,.27),4,2.6,zc);line((.45,.20),(.55,.175),3,4,zc)
zs=np.array(""",1)
s=s.replace("cool=.040","cool=.017,conf=.10")
s=s.replace("a=grow(f,g);","a=grow(f,int(g))*(1 if i<ROOF else float(np.clip((f+20)/110,0,1)));") if "a=grow(f,g);" in s else s.replace("a=grow(f,g)","a=grow(f,int(g))*(1 if i<ROOF else float(np.clip((f+20)/110,0,1)))")
s=s.replace("rx,ry=s*(9 if g<3 else 7)*(.5+.5*a),s*(13 if g<3 else 9)*(.4+.6*a)","k=(.75+.9*q0[i])*(1.5 if i>=ROOF else 1);rx,ry=k*s*(12 if g<3 else 9)*(.4+.6*a),k*s*(14 if g<3 else 10)*(.4+.6*a)")
s=s.replace("lv[g]+=a*fl","lv[int(g)]+=a*fl*(i<ROOF)").replace("sum(1 for q in P if","sum(1 for q in P[:ROOF] if")
s=s.replace("r.uniform(.4,1,k)","r.uniform(.05,1,k)**2.2").replace("(float(4*b),float(1.5*b*min(1,l/40)),.25)","(float(5*b),float(2.1*b*min(1,.45+l/90)),float(.35*b))").replace("(0,0),2.5)*1.6","(0,0),1.6)*.9")
s=s.replace("r=np.random.default_rng(3)","r=np.random.default_rng(3)",1).replace("k=int(4+18*","k=int(6+22*")
open('fire10.py','w').write(s)
s=open('flame.py').read()
s=s.replace(".022*dt*a+.010*dt*",".045*dt*a+.05*dt*").replace("-.004*dt)","-.006*dt)").replace("n=R(s.N[0],-t,t//4)*.55+R(s.N[1],-t//2,-t//3)*.75","n=R(s.N[0],-t,t//4)*.35+R(s.N[1],-t//2,-t//3)*.8")
open('flame.py','w').write(s)
