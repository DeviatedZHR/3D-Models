from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541()
dg=C.evaluated_depsgraph_get()
print('EXTRA',[(a.name,len(a.data.vertices),[m.name for m in a.data.materials if m])for a in s.objects if a.type=='MESH' and not a.hide_render and a not in o.values()])
for k in ('0955','0956','0941','0942','0952','0000','0612','0948','0953'):
 ob=o[k];p,t=b16.geom(ob,dg)
 print(k,len(ob.data.vertices),len(p),len(t),ob.matrix_world,[(m.name,m.type)for m in ob.modifiers],ob.data.uv_layers.keys(),flush=True)
 if k in ('0955','0000','0612'):
  print([(n.name,n.type) for n in ob.data.materials[0].node_tree.nodes if n.type in ('BSDF_PRINCIPLED','EMISSION','BUMP','TEX_COORD','TEX_IMAGE','MIX_SHADER','NORMAL_MAP','OUTPUT_MATERIAL')])
 if k in ('0955','0956','0941','0942'):
  np.savez(ROOT541/f'Temp/access{k}.npz',p=p,t=t)
  if k=='0955':
   for mod in ob.modifiers:
    if mod.type=='NODES':print('nodes',[(x.type,x.name)for x in mod.node_group.nodes][:38])

