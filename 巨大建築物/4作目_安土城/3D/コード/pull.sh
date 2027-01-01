cd /home/claude/fantom && git pull -q --no-rebase origin claude/project-thread-ixmt1c >/dev/null 2>&1
S=4作目_安土城/3D/描き出し/r; cp --update=none $S/*.exr /home/claude/w/r/ 2>/dev/null
for f in /home/claude/w/r_old/*.exr; do b=$(basename $f); cmp -s $S/$b /home/claude/w/r/$b && cmp -s $S/$b $f && rm -f /home/claude/w/r/$b; cmp -s $f $S/$b && [ -f /home/claude/w/r/$b ] || true; done
cd /home/claude/w; ls r | sed 's/_[0-9]*.exr//' | sort | uniq -c | awk '$2~/^(iD.|i25|i18|j09|j10|j13|j15|h02|h05|h10)$/{printf "%s:%s ",$2,$1}'; echo
