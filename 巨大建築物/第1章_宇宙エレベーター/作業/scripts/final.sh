# 全カットを連結し、音と合わせて書き出す
set -e
cd 作業/out; ls *.mp4 | sort | sed "s/.*/file '&'/" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy ../video.mp4; cd ../..
ffmpeg -v error -y -i 作業/mix_raw.wav -af "volume=4.9dB,alimiter=limit=0.7:attack=4:release=80:level=false:latency=true" -ar 48000 作業/mix.wav
ffmpeg -v error -y -i 作業/video.mp4 -i 作業/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart 第1章_未着工という現在地.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames,duration -of csv=p=0 第1章_未着工という現在地.mp4
ffmpeg -hide_banner -i 第1章_未着工という現在地.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):'
