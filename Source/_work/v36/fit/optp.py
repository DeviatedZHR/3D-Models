import bpy,numpy as np,json,sys,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
O=[s.objects[x]for x in ['35 · 安全裤 · 靛蓝贴身内层','双腿 · 原始轮廓']]
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.array(ev.matrix_world)
 P=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',P.ravel());P=(P@M[:3,:3].T+M[:3,3])*1000
 F=np.empty((len(ev.data.loop_triangles),3),'i');ev.data.loop_triangles.foreach_get('vertices',F.ravel())
 return P,F,BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
L=O[1].modifiers[1]
print('type',[(o.modifiers[0].use_deform_preserve_volume)for o in O],L.levels,L.render_levels)
s.frame_set(1);B=mesh(O[0])[0]
print(runpy.run_path(str(p/'pants.py'))['apply'](s));
o=O[0];W=np.load(p/'ps.npy')
x=np.array([v.co[:] for v in o.data.vertices])
for eps in [.28,.45,.65,.84]:
 for i,j in [(44,1.),(609,1.),(781,.8),(612,.9),(595,.4),(777,.4),(782,.3)]:
  o.data.vertices[i].co=tuple(x[i]+np.array((.42,-.90,.0))*eps*.001*j)
 o.data.update()
 for frame in [345,369]:
  s.frame_set(frame);bpy.context.view_layer.update()
  P,F,T=mesh(O[0]);Q,G,U=mesh(O[1]);V=T.overlap(U)
  ids=np.unique(F[np.array(V)[:,0]]%len(W)) if V else []
  print(eps,frame,len(V),ids,flush=True)
