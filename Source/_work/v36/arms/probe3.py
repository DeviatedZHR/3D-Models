import bpy,numpy as np,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'draft.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;bpy.context.view_layer.update()
R=s.objects['RIG_FEMEND']; skin=s.objects['肩颈 · 挂领内侧']
def geo(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data;P=np.array([e.matrix_world@p.co for p in m.vertices])*1000; F=np.array([x.vertices[:]for x in m.loop_triangles]);return P,F,BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
if (v/'patch.py').exists():print(runpy.run_path(str(v/'patch.py'))['apply'](s))
for fr in [1,85,191]:
 s.frame_set(fr)
 P,F,T=geo(skin)
 if fr==1:
  Q=P
  print(skin.name, len(P),len(skin.data.vertices),skin.data.shape_keys,[(m.type,m.show_viewport)for m in skin.modifiers],[vg.name for vg in skin.vertex_groups][:25],P.min(0),P.max(0),skin.matrix_world)
 for o in s.objects:
  if o.type!='MESH' or o.hide_render or not o.name.startswith(('31 · 肩部','31 · 钴蓝','31 · 立领','35 · 肩缝')):continue
  X,Y,t=geo(o)
  if '立领' in o.name:
   if fr==1: T0=t
   else: t=T0
  pairs=T.overlap(t)
  if pairs:
   idx=np.unique(F[np.array(pairs)[:,0]])
   print(fr,o.name,len(pairs),P[idx].min(0).round(1),P[idx].max(0).round(1),Q[idx].min(0).round(1),Q[idx].max(0).round(1))


