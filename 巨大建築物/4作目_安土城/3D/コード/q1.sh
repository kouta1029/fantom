cd /home/claude/w; export THR=2 OUT=r
if [ $1 = a ]; then python3 shots1.py c01,c03,c04,c05a,c05b,c07,c08,c10,c10n 1280 720 48; STEP=4 python3 shots1.py c02 1280 720 32 0 141
else python3 shots1.py c12,c14a,c14b,c15,c16 1280 720 48; STEP=2 python3 shots1.py c09 1280 720 32 0 40; STEP=4 python3 shots1.py c06 1280 720 32 0 170; fi
