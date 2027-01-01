import bpy,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;prev=p.parents[1]/'V43'
def world(ob):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.asarray(e.matrix_world)
 a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 return a@M[:3,:3].T+M[:3,3]
bpy.ops.wm.open_mainfile(filepath=str(next(prev.glob('*游戏运行版.blend'))),load_ui=False,use_scripts=False)
s=bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('40'))
o=s.objects['Game_0947']; skin=s.objects['Game_0559']
for frame in [1,750,844,1192,1350]:
 s.frame_set(frame)
 surf=BVHTree.FromPolygons(world(skin),[f.vertices[:] for f in skin.data.polygons])
 x=world(o)
 print(frame,o.matrix_world)
 for j in [78, 79, 80, 81, 82, 83,84,85, 157, 159, 160, 164, 165, 166, 167]:
  v=x[j];a,n,k,d=surf.find_nearest(v);sn=np.sign(np.dot(v-a,n))
  print(j, np.round(v*1000,1),np.round((v-a)*1000,1),np.round(n,2),round(d*sn*1000,2),k)

