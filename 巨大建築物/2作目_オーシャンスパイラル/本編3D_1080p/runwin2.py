"""runwin.py の続き。いま動いている分が終わるのを待ってから、追加のカットを描く。
  python runwin2.py 番号      番号は、動いている runwin.py のプロセス番号
stop.txt を置くと、待っているあいだでも描いているあいだでも止まる。"""
import ctypes, os, sys, time
import runwin as r

r.LIST = r.LIST + [('c_sea.py', '1-1'), ('c_spiral.py', '7-1'), ('c_bed.py', '6-1'), ('c_bed.py', '6-2'), ('c_fish.py', '5-2a'), ('c_city.py', '7-9b')]


def wait(pid):
    """前の分が終わるまで待つ。stop.txt で止めたら False"""
    if r.WIN:
        k = ctypes.WinDLL('kernel32', use_last_error=True); k.OpenProcess.restype = ctypes.c_void_p; k.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        h = k.OpenProcess(0x00100000, False, pid)
        alive = (lambda: k.WaitForSingleObject(h, 0) == 0x102) if h else (lambda: False)
    else:
        alive = lambda: os.path.exists(f'/proc/{pid}')
    while alive():
        if os.path.exists(r.R + 'stop.txt'): return False
        time.sleep(3)
    return not os.path.exists(r.R + 'stop.txt')


if __name__ == '__main__':
    r.log('追加分の待ち', sys.argv[1], 'が終わったら、残りを描く')
    if wait(int(sys.argv[1])): r.run()
    else: r.log('stop.txt があるので、追加分は描かない')
