# $1名前 $2開始 $3長さ
export MSYS_NO_PATHCONV=1
O=../確認用/確認用_$1.mp4
A="-v error -y -ss $2 -t $3 -i ../投稿用/宇宙エレベーター_全編.mp4 -vf scale=960:540 -c:v libx264 -threads 5 -preset medium -b:v 250k -maxrate 600k -bufsize 1800k -passlogfile $4/pl$1"
ffmpeg $A -pass 1 -an -f null NUL && ffmpeg $A -pass 2 -c:a aac -b:a 48k -ac 1 -movflags +faststart $O; ls -la $O
