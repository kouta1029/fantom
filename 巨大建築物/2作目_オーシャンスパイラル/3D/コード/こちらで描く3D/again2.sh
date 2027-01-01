#!/bin/bash
# 前の一覧が終わったら、直した一覧をもう一度なめる(できているものは飛ばす)。一覧の最後まで3回
while kill -0 $1 2>/dev/null; do sleep 5; done
cd /home/claude/bl; for k in 1 2 3; do NT=2 ./runclips2.sh clips2.txt; done
