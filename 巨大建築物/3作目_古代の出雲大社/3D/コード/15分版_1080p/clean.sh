# 1080pができた絵は、前の720pの絵を空にして場所をあける(名前の一覧だけ使う)
cd ~/hd; for f in $(find iz*/k iz*/r -name '*.exr' -type f ! -name '*.tmp*' -mmin +2); do o=/root/$f; [ -s "$o" ] && [ ! -L "$o" ] && : > "$o"; done; df -h /root | tail -1 | awk '{print $4}'
