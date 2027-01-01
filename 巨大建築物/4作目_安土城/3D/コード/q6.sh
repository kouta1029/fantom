cd /home/claude/w; export THR=2 OUT=r
r(){ STEP=$2 python3 shots5.py $1 1280 720 $3 0 $4; }
if [ $1 = b ]; then r h03,h07,h17,i02,i10,i16 1 20 1; r j02 6 14 67; r h05 4 14 141; r h02 4 12 121; r h12 3 12 142; r i17 6 14 97; r j13 4 14 112
else while pgrep -f "q5.sh a" >/dev/null; do sleep 3; done; r e14 4 12 165; r i11 3 12 43; r h10 2 12 92; r j08 4 14 109; r h11 4 12 169; fi
