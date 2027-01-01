import bpy,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v395/arm/hold/final_turnleft.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda sc:sc.name);bpy.context.window.scene=s;s.frame_set(1)
G=bpy.context.evaluated_depsgraph_get()
for o in s.objects:
 if o.type!='MESH':continue
 if o.name.startswith(('31 ·','双腿','手掌','35 · 安全','银发 · 11','S_actor_endminf_face','38 · 座垫')):
  e=o.evaluated_get(G)
  print(o.name,len(o.data.vertices),len(e.data.vertices),len(e.data.polygons),flush=True)
  if o.name.startswith('手掌'):
   print('GROUPS',[(v.index,v.name)for v in o.vertex_groups if any(x in v.name for x in ('Hand','Wrist','Finger','Forearm','Arm'))][:50],flush=True)
   def weights(v):return max(((g.weight,o.vertex_groups[g.group].name)for g in v.groups),default=(0,'none'))[1]
   from collections import Counter
   print(Counter(weights(v)for v in e.data.vertices))

