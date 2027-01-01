import bpy as b
from pathlib import Path
import json,hashlib
base=Path(__file__).resolve().parents[2]/'V49'
for g in ('game','master'):
 b.ops.wm.open_mainfile(filepath=str(base/'Model'/'Blender'/(g+'.blend')))
 for i in b.data.images:
  if 'upper' in i.name.lower()+i.filepath.lower():print(i.name,hashlib.sha256(i.packed_file.data).hexdigest())
 for o in b.data.objects:
  if o.type=='MESH' and (len(o.data.vertices)==208 or any(m and ('夹层' in m.name or '腋' in m.name) for m in o.data.materials)):
   print(g,o.name,len(o.data.vertices),[(m.name, list(m.diffuse_color)) for m in o.data.materials])
   if g=='game' and o.name=='Game_0943':
    for m in o.data.materials:
     for n in m.node_tree.nodes:
      if 1:print(n.type,n.name,[(p.name,list(p.default_value)) for p in n.inputs if p.type=='RGBA' and not p.is_linked],[(p.name,list(p.default_value)) for p in n.outputs if p.type=='RGBA' and hasattr(p,'default_value')],[(p.name, p.default_value) for p in n.inputs if p.type=='VALUE' and hasattr(p,'default_value') and not p.is_linked][:3])

