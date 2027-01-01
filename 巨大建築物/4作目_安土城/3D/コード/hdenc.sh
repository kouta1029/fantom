# 1080pを4つに分けて同時に圧縮し、つないで音を重ねる: bash hdenc.sh
cd /home/claude/w; mkdir -p enc; N=23580; Q=5904; r=0
for i in 0 1 2 3; do s=$((i*Q)); n=$Q; [ $i = 3 ] && n=$((N-s)); ffmpeg -y -loglevel error -framerate 24 -start_number $s -i fah/%06d.jpg -frames:v $n -c:v libx264 -preset medium -crf ${CRF:-19} -maxrate 12M -bufsize 24M -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" -g 48 enc/p$i.mp4 & done; wait
printf "file 'p%d.mp4'\n" 0 1 2 3 > enc/l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i enc/l.txt -i film_f.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 982.5 enc/out.mp4; ls -la enc; ffprobe -v error -count_packets -show_entries stream=width,height,nb_read_packets,duration -of csv enc/out.mp4
