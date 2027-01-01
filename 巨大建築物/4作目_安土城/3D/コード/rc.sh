# 使い方: sh rc.sh 1-14 5-1 ...  カットを3つずつ並べて組み直す
for k in "$@"; do echo $k; done | xargs -P 3 -I{} sh -c 'k={}; c=${k%%-*}; python3 ch$c.py $k f$c > done/rc_$k.log 2>&1; grep -i error done/rc_$k.log | sed "s/^/$k /"'
