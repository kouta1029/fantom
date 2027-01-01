cd /home/claude/w; export THR=2 OUT=r
if [ $1 = a ]; then python3 shots1.py c04,c05a,c05b,c07,c08,c10 1280 720 32; STEP=6 python3 shots1.py c02 1280 720 16 0 145
else python3 shots1.py c10n,c14a,c14b,c15,c16 1280 720 32; STEP=2 python3 shots1.py c09 1280 720 16 0 40; STEP=6 python3 shots1.py c06 1280 720 16 0 175; fi
