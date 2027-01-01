#!/bin/bash
# 1080pの本番。使い方: run1080.sh 一覧 (1行に「ファイル ショット…」)。できたものは clip/ と clip/{id}.ok。途中からでも再開できる
cd /home/claude/bl; mkdir -p clip
while read -r f ids; do for s in $ids; do [ -f clip/$s.ok ] && continue; mkdir clip/$s.lock 2>/dev/null || continue; RES=1080 QL=1 nice -n 3 timeout 7000 python3 $f clip $s >> clips1080.log 2>&1 && touch clip/$s.ok; rmdir clip/$s.lock; done; done < $1
