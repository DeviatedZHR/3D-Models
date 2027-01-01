import bpy,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
from common49 import *
for role in ['game','master']:
 s=load(models/(role+'.blend'))
 print('CHK',role,s.name,s.frame_current,len(s.objects),[(o.name,len(o.data.bones)) for o in s.objects if o.type=='ARMATURE'])
 for o in s.objects:
  if o.name in [*(names[key] if role=='master' else key for key in ['Game_0937','Game_0938','Game_0940','Game_0946']), 'Game_0943'] or (o.type=='MESH' and len(o.data.polygons)==199):
   print('CHK',o.name,o.data.name,len(o.data.vertices),len(o.data.polygons),[i.name for i in o.data.materials],[(m.name,m.type,getattr(getattr(m,'object',None),'name',None),m.show_viewport) for m in o.modifiers],len(o.vertex_groups),[g.name for g in o.vertex_groups[0:4]],len(o.data.shape_keys.key_blocks) if o.data.shape_keys else None,o.parent.name if o.parent else '',o.users_collection[0].name)
   print('CHK',o.data.vertices[0].co[:], list(o.matrix_world.translation),o.scale[:],[(o.vertex_groups[g.group].name,g.weight) for g in o.data.vertices[0].groups])
 print('CHK',[o.name for o in s.objects if o.name.startswith('31 ')])
