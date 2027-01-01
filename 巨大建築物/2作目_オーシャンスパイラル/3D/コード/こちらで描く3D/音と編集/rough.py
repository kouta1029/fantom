"""仮編集: 冒頭40秒の映画版 + 本編105ショット を720pでつなぎ、音をのせる
環境変数 RES=1080 なら、納品用の1080pで作る
使い方: rough.py seg [id …]   ショットごとの部品を作る(できているものは飛ばす)
        rough.py join 出力     つないで音をのせる(足りないものは、名前だけの黒い画面で埋める)"""
import json,os,sys,subprocess as sp
from concurrent.futures import ThreadPoolExecutor
B='/home/claude/';P='/mnt/project-files/2作目_オーシャンスパイラル/';HD=os.environ.get('RES')=='1080';WH=(1920,1080) if HD else (1280,720);S=B+('snd/seg1080/' if HD else 'snd/seg/');FD='final' if HD else 'final720';os.makedirs(S,exist_ok=True)
D=json.load(open(B+'fig/timeline.json'));SH=D['shots'];OP=P+'冒頭/深海都市オーシャンスパイラル_冒頭40秒_映画版%s.mp4'%('' if HD else '_確認用720p')
X=['-an','-c:v','libx264','-preset','slow' if HD else 'veryfast','-crf','16' if HD else '17',*(['-maxrate','16M','-bufsize','32M','-chroma_sample_location','unspecified'] if HD else []),'-pix_fmt','yuv420p','-g','48','-bf','2','-x264-params','scenecut=0:open-gop=0:threads=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','24000']
fr=lambda s:round((s['t']+s['d'])*24)-round(s['t']*24)
def n(p): return int(sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(',') or 0)
def src(s): return P+'図解/カット_1080p/%s.mp4'%s['id'] if s['kind']=='図解' else B+'bl/%s/%s.mp4'%(FD,s['id'])
def seg(s):
    o=S+s['id']+'.mp4';a=src(s);k=fr(s)
    if not os.path.exists(a): return s['id'],'まだない'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(a) and n(o)==k: return s['id'],'ok'
    m=n(a)
    if s['kind']!='図解' and m==k: import shutil;shutil.copyfile(a,o+'.part.mp4');os.replace(o+'.part.mp4',o);return s['id'],'作成(写し)'
    vf='scale=%d:%d:flags=lanczos,fps=24,tpad=stop_mode=clone:stop_duration=3,setsar=%s'%(*WH,'0' if HD else '1')
    r=sp.run(['nice','-n','4','ffmpeg','-v','error','-y','-i',a,'-vf',vf,'-frames:v',str(k),*X,o+'.part.mp4'],capture_output=True,text=True)
    if r.returncode: return s['id'],'失敗 '+r.stderr[-200:]
    os.replace(o+'.part.mp4',o);return s['id'],f'作成 {n(o)}/{k}'+('' if m==k else f' (元は{m}コマ)')
if sys.argv[1]=='seg':
    ids=sys.argv[2:];T=[s for s in SH if not ids or s['id'] in ids]
    with ThreadPoolExecutor(2) as ex: R=list(ex.map(seg,T))
    print(' / '.join(f'{a} {b}' for a,b in R if b not in('ok','まだない')));print('ok',sum(b=='ok' or b.startswith('作成') for _,b in R),'まだ',' '.join(a for a,b in R if b=='まだない'))
if sys.argv[1]=='join':
    out=sys.argv[2];L=[];o=S+'opening.mp4'
    if not os.path.exists(o): sp.run(['ffmpeg','-v','error','-y','-i',OP,'-vf','scale=%d:%d,fps=24,setsar=%s'%(*WH,'0' if HD else '1'),'-frames:v','960',*X,o],check=True)
    L.append(o);miss=[]
    for s in SH:
        p=S+s['id']+'.mp4';k=fr(s)
        if not os.path.exists(p) or n(p)!=k:
            miss.append(s['id']);p=S+'none_'+s['id']+'.mp4'
            sp.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=0x05080c:s=%dx%d:r=24'%WH,'-vf',"drawtext=text='%s':fontcolor=0x778899:fontsize=40:x=(w-tw)/2:y=(h-th)/2"%s['id'],'-frames:v',str(k),*X,p],check=True)
        L.append(p)
    open(S+'list.txt','w').write(''.join(f"file '{p}'\n" for p in L))
    v=['-c:v','copy'] if HD or 'copy' in sys.argv else ['-c:v','libx264','-preset','fast','-crf','23','-maxrate','2200k','-bufsize','4400k','-pix_fmt','yuv420p','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']   # 確認用は、スマホで開ける大きさにする
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',S+'list.txt','-i',B+'snd/mix_master.wav','-map','0:v','-map','1:a',*v,'-c:a','aac','-b:a','320k' if HD else '192k','-ar','48000','-movflags','+faststart',out],check=True)
    print('足りない',miss,'コマ数',n(out),'予定',round(D['total']*24))
