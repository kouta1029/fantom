X='<div class=t style="left:44px;top:18px;font-size:236px;letter-spacing:.02em">深海</div><div class=t style="right:44px;top:18px;font-size:236px;letter-spacing:.02em;margin-right:-.02em">都市</div>'
python3 city.py /root/n/$1.exr ${2:-960} ${3:-32} >$1.log 2>&1; python3 post.py $1.exr $1.png >/dev/null; node txt.cjs /root/n/$1.png /root/n/$1.jpg "$X" ${4:-1}
