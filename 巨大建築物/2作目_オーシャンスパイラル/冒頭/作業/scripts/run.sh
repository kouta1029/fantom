# 本番の連番。100コマずつ区切り、途中から再開できる
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
go(){ for try in 1 2 3; do "$B" -b --factory-startup -P scripts/shot.py -- $1 $2 $3 seq/$1 32 >> render.log 2>&1; grep -q STOP render.log && { echo "空き容量不足で停止"; exit 3; }; n=$(for i in $(seq $2 $(($3-1))); do [ -f $(printf seq/$1/%04d.jpg $i) ] && echo; done | wc -l); [ $n = $(($3-$2)) ] && return; done; echo "失敗 $1 $2"; exit 1; }
for a in 0 100 200 300 400; do go desc $a $((a+100)); done; go desc 500 594; go dusk 0 100; go dusk 100 168
echo "完了 $(ls seq/desc seq/dusk | grep -c jpg)"; grep -c Error render.log
