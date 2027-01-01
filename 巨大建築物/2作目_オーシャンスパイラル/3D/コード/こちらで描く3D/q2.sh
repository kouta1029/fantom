#!/bin/bash
# 待ち行列(優先度を上げた版)。$1 は、いま動いている書き出しの番号。それが終わってから次へ進む
cd /home/claude/bl; if [ -n "$1" ]; then while kill -0 $1 2>/dev/null; do sleep 2; done; echo "$2" >> q.done; echo "DONE $2" >> q.log; fi
while true; do
  l=$(grep -vxFf q.done q.txt | head -1)
  if [ -z "$l" ]; then sleep 3; [ -f q.stop ] && exit; continue; fi
  t=$(date +%s); nice -n 2 timeout 3000 $l 2>&1 | grep -E "LAYER|Traceback|Error:" | grep -v CUEW >> q.log; echo "$l" >> q.done; echo "DONE $l $(( $(date +%s)-t ))s" >> q.log
done
