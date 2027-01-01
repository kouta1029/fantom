#!/bin/bash
# 自分で書いたコードの控え
D="/mnt/project-files/2作目_オーシャンスパイラル/3D/コード/こちらで描く3D"; mkdir -p "$D/図と文字" "$D/音と編集"
cp -f /home/claude/bl/*.py /home/claude/bl/*.sh /home/claude/bl/q.txt /home/claude/bl/clips1.txt /home/claude/bl/clips2.txt "$D/" 2>/dev/null
cp -f /home/claude/fig/*.js /home/claude/fig/*.cjs /home/claude/fig/*.html /home/claude/fig/*.py /home/claude/fig/timeline.json "$D/図と文字/" 2>/dev/null
cp -f /home/claude/snd/*.py "$D/音と編集/" 2>/dev/null
ls "$D" "$D/図と文字" "$D/音と編集" | wc -l
