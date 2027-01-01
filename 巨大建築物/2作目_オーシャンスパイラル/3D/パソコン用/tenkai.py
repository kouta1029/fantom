"""kit_0.bin … をつないで、このフォルダの中に展開する"""
import glob,io,os,zipfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); p=sorted(glob.glob('kit_*.bin')); b=b''.join(open(q,'rb').read() for q in p); z=zipfile.ZipFile(io.BytesIO(b)); assert z.testzip() is None; z.extractall('.'); os.makedirs('still',exist_ok=True); print('展開',len(p),'個',len(b),'バイト',len(z.namelist()),'ファイル')
