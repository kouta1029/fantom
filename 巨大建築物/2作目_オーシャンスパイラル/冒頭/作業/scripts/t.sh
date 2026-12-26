# t.sh 出力名 標本 縮小 列 コマ… : 並べた試し描き(2組に分けて同時に)
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; o=$1;s=$2;p=$3;c=$4;shift 4
"$B" -b --factory-startup -P scripts/many.py -- $o $s $p "$@" 2>&1 | grep -E "FRAME|Error|line [0-9]|STOP"; python scripts/sheet.py test/$o test/$o.jpg $c
