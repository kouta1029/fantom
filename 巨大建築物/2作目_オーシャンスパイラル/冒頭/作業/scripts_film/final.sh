# 合成→今の版の25秒以降とつなぐ→本番mp4、確認用720p。音は今の版に、すれ違いの小さな通過音だけ足した mix_film.wav
set -e
export PYTHONUTF8=1 MSYS_NO_PATHCONV=1; N=深海都市オーシャンスパイラル_冒頭40秒_映画版
seq 0 60 540 | xargs -P 4 -I{} sh -c '[ -f out_film/$(printf %04d {}).mp4 ] || python scripts_film/film.py {} $(({}+60))'
for a in 0 60 120 180 240 300 360 420 480 540; do echo "file '$(printf %04d $a).mp4'"; done > out_film/list.txt
for a in 0600 0720 0840; do echo "file '../out/$a.mp4'"; done >> out_film/list.txt
ffmpeg -v error -n -f concat -safe 0 -i out_film/list.txt -i mix_film.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart ../$N.mp4
ffmpeg -v error -n -i ../$N.mp4 -vf scale=1280:720 -c:v libx264 -preset medium -crf 21 -maxrate 4M -bufsize 8M -c:a aac -b:a 160k -movflags +faststart ../確認用/${N}_確認用720p.mp4
for f in ../$N.mp4 ../確認用/${N}_確認用720p.mp4; do ls -la $f; ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $f; done
