from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541()
dg=C.evaluated_depsgraph_get()
for k,ob in sorted(o.items()):
 if ob.type!='MESH' or ob.hide_render:continue
 p,t=b16.geom(ob,dg)
 print(k,len(p),np.round(p.min(0)).astype(int),np.round(p.max(0)).astype(int),ob.name,' '.join(a.name for a in ob.data.materials if a)[:65],flush=True)
print('engine',s.render.engine,s.cycles.device)

