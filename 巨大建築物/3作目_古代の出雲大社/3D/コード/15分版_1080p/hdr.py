"""いままでの描画の台本を、そのまま1.5倍(1080p)で動かす。絵は /root/hd/izN/ に置く。 hdr.py 台本 引数…"""
import sys,os,re,runpy,bpy
S_=sys.argv[1]; d=os.path.dirname(os.path.abspath(S_)); os.chdir(d); sys.argv=sys.argv[1:]; sys.path[0]=d
P=re.compile(r'^/root/(iz\d*)/(k|r|s)/')
def hd(p):
    q=os.path.realpath(os.path.dirname(os.path.join(os.getcwd(),p)))+'/'+os.path.basename(p) if isinstance(p,str) and p.endswith('.exr') else None
    if q and P.match(q): q=q.replace('/root/','/root/hd/',1); os.makedirs(os.path.dirname(q),exist_ok=True); return q
    return p
class PX:
    def __init__(s,o,**k): s.__dict__.update(k); s._o=o
    def __getattr__(s,n): return getattr(s._o,n)
R0=bpy.ops.render.render
def ren(*a,**k): r=bpy.context.scene.render; r.resolution_percentage=150; bpy.context.scene.cycles.use_light_tree=sum(o.type=='LIGHT' and not o.hide_render and o.data.energy>0 for o in bpy.context.scene.objects)>1; r.filepath=hd(r.filepath); return R0(*a,**k)
bpy.ops=PX(bpy.ops,render=PX(bpy.ops.render,render=ren))
import json
NK={}
for z in('iz','iz1','iz2'):
    try: NK[z]=set(json.load(open(f'/root/hd/nk_{z}.json')))      # 使わないコマは描かない
    except OSError: pass
def ex_(p):
    q=hd(p)
    m=re.match(r'^/root/hd/(iz[12]?)/k/(\d{4})\.exr$',q) if isinstance(q,str) else None
    if m and m[1] in NK and int(m[2]) not in NK[m[1]]: return True
    return e0(q)
e0,r0=os.path.exists,os.replace
os.path.exists=ex_; os.replace=lambda a,b:r0(hd(a),hd(b))
runpy.run_path(os.path.basename(S_),run_name='__main__')
