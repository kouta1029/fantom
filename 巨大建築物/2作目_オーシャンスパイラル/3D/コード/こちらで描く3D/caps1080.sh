#!/bin/bash
# できた1080pの動画から順に、文字を重ねて(final)、納品用の部品にする。63本そろったら終わる
cd /home/claude/fig; export NODE_PATH=$(npm root -g); B=/home/claude/bl; mkdir -p $B/final
while true; do ids=""; n=0
 for o in $B/clip/*.ok; do [ -e "$o" ] || continue; s=$(basename $o .ok); f=$B/final/$s.mp4; n=$((n+1)); if [ ! -f $f ] || [ $B/clip/$s.mp4 -nt $f ]; then ids="$ids $s"; fi; done
 if [ -n "$ids" ]; then SRC=clip DST=final N=1 nice -n 3 node ov.cjs clip $ids >> $B/caps1080.log 2>&1; RES=1080 python3 /home/claude/snd/rough.py seg $ids >> $B/caps1080.log 2>&1
 elif [ $n -ge 63 ]; then echo 全部できた >> $B/caps1080.log; exit; else sleep 15; fi
done
