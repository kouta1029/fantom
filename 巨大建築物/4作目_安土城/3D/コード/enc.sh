ffmpeg -y -v error -framerate 24 -i f/%05d.jpg -i mix.wav -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart trailer.mp4
