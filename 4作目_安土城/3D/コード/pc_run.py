"""PCのBlenderで描く入口。
blender -b --factory-startup --python pc_run.py -- shots2.py 名前,.. 幅 高さ サンプル [始め 終わり]
環境変数: OUT=出力フォルダ STEP=コマの間隔 GPU=OPTIX/CUDA/HIP/ONEAPI CODEC=DWAA"""
import sys,os,runpy
H=os.path.dirname(os.path.abspath(__file__));a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,H);sys.argv=[os.path.join(H,a[0])]+a[1:];runpy.run_path(sys.argv[0],run_name='__main__')
