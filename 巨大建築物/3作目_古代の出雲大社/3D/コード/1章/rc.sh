cd ~/iz1; while pgrep -f "^python3 soil.py" >/dev/null; do sleep 3; done; python3 keys1.py 9000 2 1-7 1-2 1-5 1-8 > kc.log 2>&1
