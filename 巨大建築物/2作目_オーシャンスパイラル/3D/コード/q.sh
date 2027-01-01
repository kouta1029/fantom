#!/bin/bash
# 仕上げ解像度のレイヤーを順に書き出す待ち行列
cd /home/claude/bl; touch q.txt q.done
while true; do
  l=$(grep -vxFf q.done q.txt | head -1)
  if [ -z "$l" ]; then sleep 3; [ -f q.stop ] && exit; continue; fi
  t=$(date +%s); nice -n 12 timeout 3000 $l 2>&1 | grep -E "LAYER|Traceback|Error:" | grep -v CUEW >> q.log; echo "$l" >> q.done; echo "DONE $l $(( $(date +%s)-t ))s" >> q.log
done
