cd /home/claude/w; while pgrep -f q2.sh >/dev/null; do sleep 5; done
mkdir -p r_new; (THR=2 OUT=r_new python3 shots.py 1b,1a,5z,5,4a 1280 720 40)& python3 fireset.py o/fire2 1280 720 40; wait
