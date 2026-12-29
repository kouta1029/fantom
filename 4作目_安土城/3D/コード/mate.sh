# 使い方: bash mate.sh 秒  描き出しを見守る。止まった作業は起こし、PCの絵を取り込む
e=$((SECONDS+$1)); s0=$(ls r1080|wc -l)
while [ $SECONDS -lt $e ]; do
  for i in 1 2; do pgrep -f "r_go.py $i" >/dev/null || { grep -q おわり rq/w$i.log || { echo "描き出し$i を再開"; for l in rq/*.lock; do k=$(basename $l .lock); s=${k%_*}; f=${k##*_}; pgrep -f "shots.*py $s 1920" >/dev/null || [ -e r1080/${s}_$f.exr ] || rm -f $l; done; nohup python3 r_go.py $i >> rq/w$i.log 2>&1 & }; }; done
  pgrep -f "hdgo.py" >/dev/null || { grep -q おわり rq/g1.log || { echo 組み立てを再開; for l in rq/ok/*.lock; do [ -e "${l%.lock}.done" ] || rm -f "$l"; done; nohup python3 hdgo.py 1 >> rq/g1.log 2>&1 & }; }
  grep -q 失敗 rq/g1.log && { echo 失敗あり; break; }
  sleep 15
done
(cd /home/claude/fantom && timeout 60 git fetch -q origin claude/project-thread-ixmt1c && git merge -q --ff-only FETCH_HEAD 2>&1 | tail -1; cp -n "4作目_安土城/3D/描き出し/r1080/"*.exr /home/claude/w/r1080/ 2>/dev/null)
echo "$(date +%H:%M) 絵 $s0 → $(ls r1080|wc -l) / 1668、組み終わり $(ls rq/ok/*.done 2>/dev/null|wc -l)/$(python3 -c "import json;print(len(json.load(open('rq/deps.json'))))")"; tail -n 2 rq/w1.log | cut -c1-200; tail -n 2 rq/w2.log| cut -c1-200; tail -n 3 rq/g1.log | cut -c1-300; tail -n1 rq/fire.log | cut -c1-200; ls o/hd | wc -l; df -h /home | tail -1 | awk '{print $4}'
