cd ~/iz1; n=$(( ($#+1)/2 )); a=("$@"); A=""; B=""; for i in "${!a[@]}"; do if [ $i -lt $n ]; then A="$A f=${a[$i]}"; else B="$B f=${a[$i]}"; fi; done
(timeout 200 python3 keys1.py 170 2 $A 2>&1 | grep -E "^T|Error:|Trace")& [ -n "$B" ] && timeout 200 python3 keys1.py 170 2 $B 2>&1 | grep -E "^T|Error:|Trace"; wait; python3 sh.py "$@"
