#!/bin/bash
# 使い方: runclips.sh 一覧 (1行に「ファイル ショット…」)。720pの確認用を、順番に書き出す
cd /home/claude/bl
while read -r f ids; do for s in $ids; do [ -f clip720/$s.ok ] && continue; RES=720 QL=.75 nice -n 3 timeout 3000 python3 $f clip $s >> clips.log 2>&1 && touch clip720/$s.ok; done; done < $1
