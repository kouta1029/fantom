cd ~/hd; echo "3D $(find iz*/k iz*/r iz*/s -name '*.exr' -type f | grep -v tmp | wc -l) 映像 $(ls seg/*.mp4 | grep -vc '\.t\.') 本 前のコマ $(ls iz/f iz1/f iz2/f 2>/dev/null | grep -c 'jpg$')"; tail -n 3 q.log; grep -hi "error\|Traceback" go?.log j/*.log N?.log 2>/dev/null | grep -v CUEW | tail -3; ps aux | grep "[h]dr.py /root\|[h]dgo.py" | grep -v "sh -c" | awk '{print $12,$13,$14,$15}' | tr '\n' ';'; df -h /root | tail -1 | awk '{print $4}'; date +%H:%M
python3 - <<'P'
import subprocess
t=0
import glob
for f in glob.glob('/root/hd/seg/*.mp4'):
    if '.t.' in f: continue
    t+=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0)
print('できた長さ',round(t),'秒 / 831')
P
