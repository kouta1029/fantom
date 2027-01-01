# 声と曲を合わせて、確認用の1本にする
ffmpeg -y -v error -framerate 24 -i f/%04d.jpg -i mix.wav -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:v libx264 -preset medium -crf 20 -maxrate 1180k -bufsize 2360k -c:a aac -b:a 192k -movflags +faststart o/t.mp4
