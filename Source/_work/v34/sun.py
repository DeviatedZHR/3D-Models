import bpy,json,sys,math,numpy as np
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'shared/v33/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;bpy.context.view_layer.update()

from mathutils import Vector
for o in s.objects:
 if o.type=='LIGHT':print(o.name,o.users_scene,tuple(o.matrix_world.to_quaternion()@Vector((0,0,1))),tuple(o.rotation_euler),o.animation_data,o.parent)
for o in [s.objects['S_actor_endminf_face_01_lod0']]:
 print(o.matrix_world)
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.data
 for i in range(11):
  pts=np.array([ev.matrix_world@me.vertices[x].co for f in me.polygons if f.material_index==i for x in f.vertices])
  if len(pts):print(i,pts.min(0).round(5),pts.max(0).round(5))
print(s.cycles.transparent_max_bounces,s.cycles.samples)
