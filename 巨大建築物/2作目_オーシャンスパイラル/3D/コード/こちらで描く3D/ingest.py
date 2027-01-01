"""パソコンで描けた1080pの動画を確かめて、clip/ に入れる: ingest.py id …"""
import sys,os,json,shutil,subprocess as sp
U='/mnt/user-data/uploads/2作目_オーシャンスパイラル/本編3D_1080p/clip/';C='/home/claude/bl/clip/';D={s['id']:s for s in json.load(open('/home/claude/fig/timeline.json'))['shots']}
for i in sys.argv[1:]:
    p=U+i+'.mp4'; s=D[i]; k=round((s['t']+s['d'])*24)-round(s['t']*24)
    r=sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=width,height,nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().split(',')
    ok=r[:2]==['1920','1080'] and int(r[2])==k; print(i,r,'予定',k,'ok' if ok else 'だめ')
    if ok: shutil.copyfile(p,C+i+'.part'); os.replace(C+i+'.part',C+i+'.mp4'); open(C+i+'.ok','w').close()
