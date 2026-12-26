"""いま動いている本番(runwin2.py)が終わるのを待ってから、トンネルのカットを Blender で描き始める。
  python tonneru_machi.py 待つ番号 "blender.exe の場所"
stop.txt をこのフォルダに置くと、待っているあいだでも、描いているあいだ(いまのコマの後)でも止まる。記録は tonneru.log。"""
import ctypes, os, subprocess, sys, time
R = os.path.dirname(os.path.abspath(__file__)) + os.sep; pid, bl = int(sys.argv[1]), sys.argv[2]
log = open(R + 'tonneru.log', 'a', encoding='utf-8', buffering=1)
def L(*a): log.write(time.strftime('%H:%M:%S ') + ' '.join(map(str, a)) + '\n'); log.flush()
k = ctypes.WinDLL('kernel32', use_last_error=True); k.OpenProcess.restype = ctypes.c_void_p; k.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
h = k.OpenProcess(0x00100000, False, pid); L('待ち', pid, 'が終わったら描く' if h else 'は、もう終わっている')
while h and k.WaitForSingleObject(h, 0) == 0x102:
    if os.path.exists(R + 'stop.txt'): L('stop.txt があるので、描かない'); sys.exit()
    time.sleep(3)
p = subprocess.Popen([bl, '-b', R + 'tun1920.blend', '-P', R + 'tonneru_cpu.py', '--', '8', '0', '138', '1'], stdout=log, stderr=subprocess.STDOUT, cwd=R, creationflags=0x4000 | 0x08000000)
L('描き始め 番号', p.pid); L('終わり', p.wait())
