# 本番の連番(594コマ)。1本ずつ、できているコマは飛ばすので何度でも再開できる
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
for try in 1 2 3; do
  for r in "0 72" "72 132" "132 192" "192 252" "252 324" "324 420" "420 510" "510 594"; do "$B" -b --factory-startup -P scripts_film/shot.py -- desc $r seq_film/desc 24 >> render_film.log 2>&1; [ $? = 3 ] && { echo "空き不足で停止"; exit 3; }; tail -40 render_film.log | grep -q "^STOP" && { echo "空き不足で停止"; exit 3; }; done
  n=$(ls seq_film/desc | grep -vc tmp); [ "$n" = 594 ] && break
done
echo "完了 $n / 594"; echo "エラー $(grep -cE 'Traceback|STOP' render_film.log)"
