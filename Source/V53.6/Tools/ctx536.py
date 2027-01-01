import sys,os,json,time
from pathlib import Path
sys.dont_write_bytecode=True
R6=Path(__file__).resolve().parents[1];U6=R6/'Temp';A6=R6/'Audit';P6=R6/'Blender/基石少女-V53.6-体型与衣物.blend'
B5=R6.parent/'V53.5';P5=next((B5/'Blender').glob('*.blend'))
sys.path.insert(0,str(B5/'Tools'))
import kit535 as k
import numpy as np
old=np.load(k.U/'film.npy',mmap_mode='r')
pc=len(k.v);scut=pc+len(k.q)
def dump6(n,obj):(A6/n).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')

