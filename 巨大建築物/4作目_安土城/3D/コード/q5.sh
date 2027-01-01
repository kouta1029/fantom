cd /home/claude/w; export THR=2
if [ $1 = b ]; then mkdir -p r_new; OUT=r_new python3 shots.py 1b 1280 720 32; python3 fireset.py o/fire2 1280 720 32; OUT=r_new python3 shots.py 1a,5z,5,4a 1280 720 32
else while pgrep -f "shots1.py c02" >/dev/null; do sleep 3; done; OUT=r python3 shots5.py d03,d08,d12,e01,e02,e05,e06,e10,e13 1280 720 20; OUT=r STEP=3 python3 shots5.py e03 1280 720 14 0 40; OUT=r STEP=3 python3 shots5.py e06b 1280 720 14 9 55; OUT=r STEP=4 python3 shots5.py e11 1280 720 14 0 49; fi
