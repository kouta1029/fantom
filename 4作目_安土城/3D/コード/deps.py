"""カットごとに使う3Dの場面を、組み立てのコードから拾う。 deps.py -> rq/deps.json"""
import ast,json,importlib,re,sys
SC={}
for p in('rq/list.txt','rq/pc.txt'):
    for l in open(p):
        q=l.split()
        if len(q)>=3 and q[0][0]!='#': SC.setdefault(q[0],set()).update(int(x) for x in q[2].split(','))
        elif len(q)==2 and q[0][0]!='#': SC.setdefault(q[0],set()).update(int(x) for x in q[1].split(','))
mods={m:ast.parse(open(m+'.py').read()) for m in['comp','film']+[f'ch{i}' for i in range(1,8)]}
fn={(m,n.name):n for m,t in mods.items() for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def find(m,name):
    for q in [m]+['comp','film']+[f'ch{i}' for i in range(1,8)]:
        if (q,name) in fn: return q,name
def walk(m,n,k,out,seen):
    if isinstance(n,(ast.If,ast.IfExp)):
        try: v=eval(compile(ast.Expression(n.test),'','eval'),{'k':k})
        except Exception: v=None
        ys=n.body if isinstance(n.body,list) else [n.body];no=n.orelse if isinstance(n.orelse,list) else [n.orelse]
        for x in ([n.test] if v is None else [])+(ys if v is not False and v is not None and v or v is None else [])+(no if not v else []): walk(m,x,k,out,seen)
        return
    if isinstance(n,ast.Constant) and isinstance(n.value,str):
        s=n.value
        if s in SC: out.add(s)
        g=re.match(r"(?:r/)?([a-zA-Z0-9]+)_\*?",s)
        if g and g[1] in SC: out.add(g[1])
        g=re.match(r"([a-z]\d\d)\*?$",s)
    if isinstance(n,ast.Call):
        nm=n.func.id if isinstance(n.func,ast.Name) else n.func.attr if isinstance(n.func,ast.Attribute) else None
        f=find(m,nm) if nm else None
        if f and f not in seen and nm not in('draw','shot'): seen.add(f);walk(f[0],fn[f],k,out,seen)
        if nm=='Still' or nm in('Any_','Seq'): 
            a=n.args[0] if n.args else None
            if a is not None and not isinstance(a,ast.Constant): out.add('?'+ast.unparse(a))
    for c in ast.iter_child_nodes(n): walk(m,c,k,out,seen)
R={}
for i in range(1,8):
    C=importlib.import_module(f'ch{i}')
    for p in C.P: o=set();walk(f'ch{i}',fn[f'ch{i}','draw'],p['id'],o,set());R[p['id']]=sorted(o)
import edl
for s in edl.S:
    for k,f0,n in s['sh']: o=set();walk('comp',fn['comp','shot'],k,o,set());o|={k} if k in SC else set();R['f:'+k]=sorted(o)
json.dump(R,open('rq/deps.json','w'),ensure_ascii=False)
json.dump({k:sorted(v) for k,v in SC.items()},open('rq/scenes.json','w'))
u=set().union(*map(set,R.values()));print('未使用',sorted(set(SC)-u));print('空',[k for k,v in R.items() if not v]);print('?',{k:[x for x in v if x[0]=='?'] for k,v in R.items() if any(x[0]=='?' for x in v)})
