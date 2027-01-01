from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
from b13 import *
bpy.ops.wm.open_mainfile(filepath=str(p13),load_ui=False)
for label in ('Z1','A1'):
 sc=next(s for s in B.scenes if s.get('trial')==label);activate(sc,0);oo=ids(sc)
 m={}
 for j in range(158*8,161*8+1):
  sc.frame_set(j//8,subframe=j%8*.125);dg=C.evaluated_depsgraph_get()
  for lab in ['Dress','0940']:
   v,t=geom(oo[lab],dg)
   m[lab]=t;m[str(j)+lab]=v
 np.savez(temp/f'{label}seat13.npz',**m)
 print(label,len(m),flush=True)

