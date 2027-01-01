import bpy as b
from pathlib import Path
import json
base=Path(__file__).resolve().parents[2]/'V49'
names=json.loads((base/'Rig'/'names.json').read_bytes()) if (base/'Rig'/'names.json').exists() else {}
for g in ('game','master'):
 b.ops.wm.open_mainfile(filepath=str(base/'Model'/'Blender'/(g+'.blend')))
 for i in b.data.images:
  if 'upper' in i.name.lower()+i.filepath.lower():print(i.name,i.filepath,list(i.size),i.packed_file is not None,i.colorspace_settings.name)
 for o in b.data.objects:
  if o.type=='MESH' and (o.name in ['Game_0938','Game_0939','Game_0943','Game_0940','Game_0937'] or any(i and i.use_nodes and any(n.type=='TEX_IMAGE' and n.image and 'upper' in n.image.name.lower() for n in i.node_tree.nodes) for i in o.data.materials)):
   print(g,o.name, len(o.data.vertices),[m.name for m in o.data.materials])
   if len(o.data.vertices) in range(90,2500):
    for m in o.data.materials:
     if not m:continue
     print('diffuse',list(m.diffuse_color))
     for n in m.node_tree.nodes:
      if n.type in ('BSDF_PRINCIPLED','TEX_IMAGE','MIX','RGB','GROUP','VALTORGB'): print(n.type,n.name,n.image.name if n.type=='TEX_IMAGE' and n.image else '',[(p.name,p.default_value if type(p.default_value) in (int,bool,str,float) else list(p.default_value)) for p in list(n.inputs)[:4] if hasattr(p,'default_value') and not p.is_linked],list(n.outputs[0].default_value) if n.type=='RGB' else '')
