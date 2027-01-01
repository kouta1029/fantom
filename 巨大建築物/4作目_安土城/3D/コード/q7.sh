cd /home/claude/w; export THR=2 OUT=r
r(){ STEP=$2 python3 shots5.py $1 1280 720 $3 0 $4; }
if [ $1 = b ]; then while pgrep -f "shots5.py h03,h07" >/dev/null; do sleep 3; done; r i11 3 12 43; r j02 6 14 67; r i17 6 14 97
else while pgrep -f "q5.sh a" >/dev/null; do sleep 3; done; r e14 4 12 165; r j08 4 14 109; fi
