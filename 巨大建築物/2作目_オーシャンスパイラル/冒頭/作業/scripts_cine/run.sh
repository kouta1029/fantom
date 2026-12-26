B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
for try in 1 2 3; do for a in 120 168 216; do "$B" -b --factory-startup -P scripts_cine/shot.py -- desc $a $((a+48)) seq_cine/desc 20 >> render_cine.log 2>&1; done; n=$(ls seq_cine/desc | grep -vc tmp); [ "$n" = 144 ] && break; done
echo "完了 $n / 144"; echo "エラー $(grep -cE 'Traceback|STOP' render_cine.log)"
