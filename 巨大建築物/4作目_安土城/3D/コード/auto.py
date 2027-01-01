"""PCの絵が届いたカットから順に組む。1つ終わるごとに取り込み直す"""
import re,os,glob,subprocess,time,sys
O='g01 g02 g03 g12 g13 g14 g14r g06 g07 g08 g10 g11 h01 h04 h08 h09 h13 h14 h16 h06 h15b i01 iDa i05 i04 i07 i10e i12 iDb iDc iDd iDe i25 i18 j05a j05b j06a j06b j16 j18a j18b j09 j10 j15'.split();O2='h05 h02 ZZ'.split()
NEED={'5-15':'g01 g14r h15b','4-8':'g10','4-9':'g10 g11 g13','4-10':'g11 g12','5-1':'g14r h01','5-2':'d12n d12m','5-4':'h04','5-5':'h05','5-6':'h06','5-8':'h08','5-9':'h09','5-10':'h10b','5-11':'h11','5-12':'h12','5-13':'h13','5-14':'h14','5-16':'h16','5-17':'g01 g14r h14 h15b','6-1':'i01','6-3':'iDa','6-9':'iDa','6-4':'i04','6-6':'i04','6-5':'i05','6-7':'i07','6-8':'iDb','6-15':'iDc iDb','6-10':'i10e','6-13':'i10e','6-12':'i12','6-18':'i18','6-21':'h12 h14','6-22':'h12 h14','6-24':'h13','6-25':'i25','6-26':'iDd','6-27':'iDe','7-1':'h16','7-2':'j02','7-3':'j02','7-4':'h14','7-5':'j05a j05b','7-6':'j06a j06b j10','7-11':'j06a j06b j10','7-8':'j08','7-9':'j09','7-10':'j10','7-12':'j13','7-14':'j15','7-15':'j16','7-17':'j18a j18b'}
FULL={'h02':31,'h05':35,'j13':110,'j09':76,'i18':35,'iDb':34,'iDc':34,'iDd':34,'i25':52}
os.makedirs('done',exist_ok=True)
while 1:
    have={re.sub(r'_\d+\.exr$','',os.path.basename(p)) for p in glob.glob('r/*.exr')}
    def ok(s):
        if s not in have: return False
        if s in FULL: return len([p for p in glob.glob(f'r/{s}_*') if time.time()-os.path.getmtime(p)>15])>=FULL[s]
        if s=='j15': return len(glob.glob('r/iDb_*'))>14
        for L in(O,O2):
            if s in L: return any(q in have for q in L[L.index(s)+1:] if q!='ZZZ') or os.path.exists('done/ALL_'+('1' if L is O else '2'))
        return os.path.exists('done/'+s)
    todo=[k for k,v in NEED.items() if not os.path.exists('done/'+k) and all(ok(s) for s in v.split())]
    if todo:
        k=todo[0];c=k[0];q=subprocess.run(['python3',f'ch{c}.py',k,f'f{c}'],capture_output=True,text=True);open('done/'+k,'w').write(q.stderr[-1500:]);print(time.strftime('%H:%M'),k,'NG '+q.stderr[-200:] if q.returncode else 'ok',flush=True)
    else: time.sleep(20)
    subprocess.run(['bash','pull.sh'],capture_output=True)
    if len(glob.glob('done/[4-7]-*'))>=len(NEED): print('全部');break
