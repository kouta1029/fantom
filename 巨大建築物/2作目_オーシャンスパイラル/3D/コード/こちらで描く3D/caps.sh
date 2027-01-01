#!/bin/bash
# できた720pの動画から順に、文字を重ねて(final720)、仮編集の部品にする。63本そろったら終わる
cd /home/claude/fig; export NODE_PATH=$(npm root -g); B=/home/claude/bl
while true; do ids=""; n=0
 for o in $B/clip720/*.ok; do s=$(basename $o .ok); f=$B/final720/$s.mp4; [ "$s" = 0-3a ] && continue; [ -f $B/clip720/$s.res ] && continue; n=$((n+1)); if [ ! -f $f ] || [ $B/clip720/$s.mp4 -nt $f ]; then ids="$ids $s"; fi; done
 if [ -n "$ids" ]; then python3 $B/grainfix.py $ids >> $B/caps.log 2>&1; SRC=clip720 DST=final720 N=1 nice -n 3 node ov.cjs clip $ids >> $B/caps.log 2>&1; python3 /home/claude/snd/rough.py seg $ids >> $B/caps.log 2>&1
 elif [ $n -ge 63 ]; then echo 全部できた >> $B/caps.log; exit; else sleep 15; fi
done
