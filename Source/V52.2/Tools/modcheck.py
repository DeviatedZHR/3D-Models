from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
f=D/'Temp/stage.blend'
openfile(f)
s=C.scene
print(s.name)
dg=C.evaluated_depsgraph_get()
for ob in s.objects:
 if ob.type!='MESH':continue
 if 'Game_'not in ob.name or not ob.name.startswith('F2'):continue
 d=np.linalg.norm(co(ob.data.vertices)-co(ob.evaluated_get(dg).data.vertices),axis=1)
 print(ob.name,(d>.000001).sum(),max(d)*1000,[(v.name,v.type)for v in ob.modifiers],flush=True)
 for md in ob.modifiers:
  if md.type=='NODES':
   print('GN',md.name,md.show_viewport,md.show_render,md.node_group.name,[(n.name,i.name,i.default_value.name)for n in md.node_group.nodes for i in n.inputs if i.type=='OBJECT' and i.default_value])
  elif md.type!='ARMATURE':print([(j,getattr(md,j,None)) for j in ['target','object','vertex_group']])
