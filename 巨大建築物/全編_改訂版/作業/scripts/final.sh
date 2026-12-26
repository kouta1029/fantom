# 全カットを連結し、音と合わせ、確認用の軽い版も作る
set -e
export PYTHONUTF8=1; O=../投稿用/宇宙エレベーター_全編.mp4
python - <<'P'
import sys,os;sys.path.insert(0,'scripts')
from film import N,ID
L=[f'{i}_{a:04d}.mp4' for i in ID for a in range(0,N[i],200)];m=[x for x in L if not os.path.exists('out/'+x)];assert not m,m
open('out/list.txt','w').write(''.join(f"file '{x}'\n" for x in L));print(len(L),'区間',sum(N.values()),'コマ')
P
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart $O
ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $O; ls -la $O
