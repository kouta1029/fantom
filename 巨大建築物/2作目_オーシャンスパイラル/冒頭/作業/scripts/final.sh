# 合成→連結→本番mp4と確認用720p
set -e
export PYTHONUTF8=1 MSYS_NO_PATHCONV=1; N=深海都市オーシャンスパイラル_冒頭40秒
for a in 0 120 240 360 480 600 720 840; do [ -f out/$(printf %04d $a).mp4 ] || echo $a; done | xargs -r -P 3 -I{} sh -c 'python scripts/comp.py {} $(({}+120))'
for a in 0000 0120 0240 0360 0480 0600 0720 0840; do echo "file '$a.mp4'"; done > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart ../$N.mp4
ffmpeg -v error -y -i ../$N.mp4 -vf scale=1280:720 -c:v libx264 -preset medium -crf 21 -maxrate 4M -bufsize 8M -c:a aac -b:a 160k -movflags +faststart ../確認用/${N}_確認用720p.mp4
for f in ../$N.mp4 ../確認用/${N}_確認用720p.mp4; do ls -la $f; ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $f; done
