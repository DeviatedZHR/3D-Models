import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx538 import *

s,oo,src=begin()
for n in ['0940','Dress']:
 o=oo[n]
 for m in [None]+list(reversed([m for m in o.modifiers if m.show_viewport])):
  if m:m.show_viewport=False
  dg=C.evaluated_depsgraph_get()
  v,f,h=indexed(o,dg)
  if n=='0940':print(m.name if m else 'base',v[[299,301,302,303,319,323,2543],:2].round(2).T.tolist(),flush=True)
  else:print(m.name if m else 'base',v[:,1].min())
 print(o.matrix_world)
 print([(u.name,u.value) for u in o.data.shape_keys.key_blocks if u.value])
