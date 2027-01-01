# 全編を1本に: fin.sh hq|pc
cd ~/hd; for d in iz5 iz6 iz7 iz8 iz9 iz10 iz11 iz12; do echo "file '/root/hd/out/${d}_$1.mp4'"; done > out/f_$1.txt
[ -e all.m4a ] || ffmpeg -y -v error -i all.wav -ar 48000 -c:a aac -b:a 320k all.m4a
ffmpeg -y -v error -f concat -safe 0 -i out/f_$1.txt -i all.m4a -map 0:v -map 1:a -c copy -movflags +faststart out/full_$1.mp4
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration:format=size,duration -of compact out/full_$1.mp4
