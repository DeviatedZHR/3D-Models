import bpy,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
for file in [next(p.parents[1].glob('*39.6*.blend')),p/'fit.blend',p/'standing.blend']:
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(1)
 o=s.objects.get('Game_0010')or s.objects['S_actor_endminf_face_01_lod0']
 print(file.name)
 for a in [o,*{nd.object for nd in o.data.materials[0].node_tree.nodes if nd.type=='TEX_COORD' and nd.object}]:
  print(a.name,np.round(np.array(a.matrix_world)[:3],4).ravel())
 for nd in o.data.materials[0].node_tree.nodes:
  if nd.type=='GROUP':
   print(nd.node_tree.name,[round(y.default_value,3)for y in nd.inputs if not y.is_linked and y.type=='VALUE'][:7])

