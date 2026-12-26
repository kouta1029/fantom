# 使い方: render.sh カット番号... (3並列、120フレームごとに分割)
export PYTHONUTF8=1
for k in "$@"; do n=$(python -c "import sys;sys.path.insert(0,'作業/scripts');import cuts;print(cuts.N['$k'])"); rm -f 作業/out/${k}_*.mp4; for ((a=0;a<n;a+=120)); do echo "$k $a $((a+120))"; done; done | xargs -P 3 -L 1 python 作業/scripts/cuts.py && ls 作業/out | wc -l
