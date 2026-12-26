"""パソコンで、本編の3Dを1080pで描く。
  python runwin.py bench   数コマだけ描いて、1コマの時間を測る
  python runwin.py run     一覧のカットを順に描いて clip/ に入れる(途中で止めても、続きのカットから再開)
同じ場所に stop.txt を置くと、描いている途中でも数秒で止まる。描き終わると自分で終わる。"""
import ctypes, json, os, shutil, subprocess as sp, sys, time

R = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'
WIN = os.name == 'nt'
FF = os.environ.get('FFMPEG', 'ffmpeg')
JOBS = int(os.environ.get('JOBS', '2'))
NT = os.environ.get('NT', str(max(2, (os.cpu_count() or 4) // JOBS - 1)))
MIN_FREE = float(os.environ.get('MIN_FREE_GB', '1.15'))
LIST = [('c_sea2.py', '2-10'), ('c_sea2.py', '1-2'), ('c_city.py', '1-4a'), ('c_sea2.py', '7-13a'), ('c_city.py', '2-5'),
        ('c_sea2.py', '7-13b'), ('c_city.py', '1-9'), ('c_sea2.py', '2-8a'), ('c_city.py', '2-8b'), ('c_city.py', '7-6'),
        ('c_sea2.py', '6-10a'), ('c_city.py', '3-6'), ('c_sea2.py', '7-13c'), ('c_city.py', '2-6a'), ('c_city.py', '1-5a'),
        ('c_spiral.py', '5-9'), ('c_spiral.py', '4-8'), ('c_spiral.py', '4-10'), ('c_spiral.py', '1-6a'), ('c_spiral.py', '5-3')]
BENCH = [('c_sea2.py', '2-10:7.5,7.6'), ('c_city.py', '1-4a:8.0,8.1'), ('c_spiral.py', '4-10:4.0,4.1')]


def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a))
    print(s, flush=True)
    with open(R + 'run.log', 'a', encoding='utf-8') as f:
        f.write(s + '\n')


def env():
    return dict(os.environ, BL_ROOT=R, RES='1080', QL='1', NT=NT, FFMPEG=FF, NUMBA_CACHE_DIR=R + 'cache',
                PYTHONUTF8='1', PYTHONIOENCODING='utf-8')


def start(f, *a):
    out = open(R + f'log_{a[-1].split(":")[0]}.txt', 'w', encoding='utf-8')
    k = dict(creationflags=0x4000 | 0x08000000) if WIN else {}      # 優先度を下げ、窓を出さない
    return sp.Popen([sys.executable, f, *a], cwd=R, env=env(), stdout=out, stderr=sp.STDOUT, **k)


def awake(on):
    if WIN:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (1 if on else 0))   # 描いている間だけ、スリープを止める


def free():
    return shutil.disk_usage(R).free / 1e9


def tail(i):
    try:
        with open(R + f'log_{i}.txt', encoding='utf-8', errors='replace') as f:
            return (f.read().strip().splitlines() or [''])[-1][:200]
    except OSError:
        return ''


def bench():
    for f, q in BENCH:
        t = time.time(); p = start(f, 'still', q); p.wait()
        with open(R + f'log_{q.split(":")[0]}.txt', encoding='utf-8', errors='replace') as g:
            log('計測', f, q, 'code', p.returncode, '全体', round(time.time() - t, 1), 's |', ' / '.join(g.read().strip().splitlines()[-2:])[:300])


def kill(p):
    if WIN:
        sp.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True)
    else:
        p.terminate()


def run():
    os.makedirs(R + 'clip', exist_ok=True); awake(True); todo = [x for x in LIST if not os.path.exists(R + f'clip/{x[1]}.ok')]; live = {}; tried = {}
    log('開始', len(todo), 'カット', '同時', JOBS, 'スレッド', NT, '空き', round(free(), 2), 'GB')
    try:
        while todo or live:
            if os.path.exists(R + 'stop.txt'):
                log('stop.txt があるので止まる'); [kill(p) for p, _, _ in live.values()]; return
            for i, (p, f, t) in list(live.items()):
                if p.poll() is None: continue
                del live[i]; ok = p.returncode == 0 and tail(i).startswith('CLIP ' + i)
                log('完了' if ok else '失敗', i, round(time.time() - t), 's', tail(i))
                if ok: open(R + f'clip/{i}.ok', 'w').close()
                elif tried.get(i, 0) < 1: tried[i] = 1; todo.append((f, i))
            while todo and len(live) < JOBS:
                if free() < MIN_FREE:
                    if not live: log('空きが', round(free(), 2), 'GB なので止まる'); return
                    break
                f, i = todo.pop(0); live[i] = (start(f, 'clip', i), f, time.time()); log('描き始め', i)
            time.sleep(2)
        log('すべて完了')
    finally:
        awake(False)


if __name__ == '__main__':
    dict(bench=bench, run=run)[sys.argv[1]]()
