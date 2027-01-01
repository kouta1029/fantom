cd /home/claude/w; export OUT=r THR=2
if [ $1 = a ]; then STEP=2 python3 shots1.py c09 1280 720 16 0 40; STEP=12 python3 shots1.py c02 1280 720 16 0 145
else STEP=12 python3 shots1.py c06 1280 720 16 0 181; fi
