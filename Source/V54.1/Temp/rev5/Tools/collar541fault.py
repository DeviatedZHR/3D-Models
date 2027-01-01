from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
def probe(s,o,label):
 s.frame_set(27);C.view_layer.update();dg=C.evaluated_depsgraph_get()
 v,f=b16.geom(o['0943'],dg);t=b16.tree(v,f);err=b16.selfcheck(t,f)
 print(label,err,len(v),v.min(0),v.max(0),flush=True)
 if len(err):
  for q in err:
   print(q.tolist(),f[q].tolist(),v[f[q]].round(3).tolist())
 np.savez(ROOT541/f'Temp/collarfault{label}.npz',v=v,f=f)
s,o=load541('B1',out)
for n in ['0943','0937']:
 a=o[n];print(n,a.name,[(m.name,m.type,m.show_viewport)for m in a.modifiers],flush=True)
 for m in a.modifiers:
  if m.type=='NODES':
   for node in m.node_group.nodes:
    if node.type=='OBJECT_INFO':print(m.name,node.inputs[0].default_value,flush=True)
probe(s,o,'B1')
mod=o['0937'].modifiers[-1];mod.show_viewport=False;probe(s,o,'withoutlapel');mod.show_viewport=True
import flow541
flow541.apply(s,o,0.);probe(s,o,'noflow')
mod.show_viewport=False;probe(s,o,'neither')
s,o=load541('A1',out);probe(s,o,'A1')
