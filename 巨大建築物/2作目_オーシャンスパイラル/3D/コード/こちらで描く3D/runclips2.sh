#!/bin/bash
# 使い方: runclips2.sh 一覧 (1行に「ファイル ショット…」)。720pの確認用を、順番に書き出す。.res は「この列で描く」という予約
cd /home/claude/bl
while read -r f ids; do for s in $ids; do [ -f clip720/$s.ok ] && [ ! -f clip720/$s.res ] && continue; RES=720 QL=.75 nice -n 3 timeout 3000 python3 $f clip $s >> clips2.log 2>&1 && touch clip720/$s.ok && rm -f clip720/$s.res; done; done < $1
