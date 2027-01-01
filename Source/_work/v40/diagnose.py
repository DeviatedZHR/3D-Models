import sys,bpy,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
for label in ['fit','A']:
 bpy.ops.wm.open_mainfile(filepath=str(p/'fit.blend' if label=='fit'else next(p.parents[1].glob('*-V39.6-*.blend'))),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
 o=s.objects['Game_0010'if label=='fit'else 'S_actor_endminf_face_01_lod0'];e=o.evaluated_get(dg)
 m=e.data;co=np.array([(e.matrix_world@v.co)[:]for v in m.vertices])
 if label=='fit': print('diff',abs(co-np.load(p/'map.npz')['10x']).max(),[(k.name,round(k.value,3))for k in o.data.shape_keys.key_blocks])
 for i in [0,10,11,12,13,14]:
  ix=sorted(set(v for f in m.polygons if f.material_index==i for v in f.vertices))
  if ix:print(label,i,len(ix),co[ix].min(0),co[ix].max(0),[n.type for n in m.materials[i].node_tree.nodes][:9],flush=True)
 print([(t.name,t.type)for t in o.modifiers])

