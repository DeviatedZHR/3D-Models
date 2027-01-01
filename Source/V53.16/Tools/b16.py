from pathlib import Path
import sys,hashlib,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.15/Tools'))
from b15 import *
prior=home
home=Path(__file__).resolve().parents[1];temp=home/'Temp';audit=home/'Audit';review=home/'Review'
sys.path.insert(0,str(home/'Tools'));sys.path.insert(0,str(home/'Bridge'))
expected='6fd8b1ce579834748e738320d56b0b54a109c6181985354d33c84c47dae778ac'
p16=home/'Blender/基石少女-V53.16-袖窿与衣片连续性.blend'
def get16(tag='D1',source=False):
 if source:
  sc,o,src=get15('C1')
  if tag=='D1':revise16(sc,o,src)
 else:
  bpy.ops.wm.open_mainfile(filepath=str(p16),load_ui=False)
  sc=next(s for s in B.scenes if s.get('trial')==tag);activate(sc,0)
  o=ids(sc);src=srcarm(sc)
 return sc,o,src
def revise16(s,o,src):
 activate(s,171)
 for name in ['inner16','side16','closure16','uv16']:
  if 'skip'+name in sys.argv:continue
  result=__import__(name).apply(s,o);C.view_layer.update()
  if name=='uv16':print('UV',str(result)[:350],flush=True)
 activate(s,0)
