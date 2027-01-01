# 章ごとに、場面をつないで書き出す。 enc.sh 章 質 名前
cd ~/hd; python3 - $1 <<'P' > out/$1.txt
import os,sys; d=sys.argv[1]; os.chdir('/root/'+d); sys.path.insert(0,'.'); import edl
for k,l in enumerate(edl.L):
    p=f'/root/hd/seg/{d}_{k:02d}.mp4'; assert os.path.exists(p),l['id']; print(f"file '{p}'")
P
[ $? = 0 ] || { echo $1 まだ; exit 1; }
nice -n 5 ffmpeg -y -v error -f concat -safe 0 -i out/$1.txt -c:v libx264 -preset medium -crf $2 -profile:v high -pix_fmt yuv420p -g 48 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 24 -an out/$1_$3.mp4 && ls -la out/$1_$3.mp4 | awk '{print $5/1e6,$9}'
