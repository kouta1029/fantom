# 3Dの仕事が1つ終わるか kick0/kick1 があると、書けるようになったコマを書く
cd ~/hd; L=-1; while true; do N=$(cat done.txt q.log 2>/dev/null | wc -l); [ -e kick$1 ] && { rm kick$1; L=-1; }; if [ "$N" != "$L" ]; then L=$N; for d in $2; do python3 hdgo.py $d $1 2 2>&1 | grep "秒\|残り\|Err"; done; fi; sleep 20; done
