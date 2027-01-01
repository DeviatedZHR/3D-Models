import bpy as b
from pathlib import Path
import json,hashlib
base=Path(__file__).resolve().parents[2]/'V49'
names=json.loads((base/'Rig'/'Blender'/'names.json').read_bytes())
for g in ('game','master'):
 b.ops.wm.open_mainfile(filepath=str(base/'Model'/'Blender'/(g+'.blend')))
 for i in b.data.images:
  if 'upper' in i.name.lower()+i.filepath.lower():
   print(i.name,hashlib.sha256(i.packed_file.data).hexdigest())
   Path(__file__).with_name('source.png').write_bytes(i.packed_file.data)
 for k in ('Game_0938','Game_0940','Game_0943'):
  o=b.data.objects.get(k if g=='game' else names[k])
  print(k,o.name,'UV range',len(o.data.uv_layers))
  for m in o.data.materials:
   print('diffuse',list(m.diffuse_color))
   for n in m.node_tree.nodes:
    print(n.type,n.name,n.node_tree.name if n.type=='GROUP' else '',[(p.name,p.default_value if type(p.default_value) in (int,bool,str,float) else list(p.default_value)) for p in n.inputs if hasattr(p,'default_value') and not p.is_linked and p.enabled and not p.hide and n.type!='BSDF_PRINCIPLED'],list(n.outputs[0].default_value) if n.type=='RGB' else '')
   print([(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])
