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
for case in [('new',True)]:
 O[0].modifiers[0].use_deform_preserve_volume=case[1]
 for frame in [1,345,369,339,351,341,343,347,349,363,365,367,371]:
  s.frame_set(frame);bpy.context.view_layer.update()
  P,F,T=mesh(O[0]);Q,G,U=mesh(O[1])
  V=T.overlap(U)
  ds=[]
  for q in P:
   v,n,k,d=U.find_nearest(q);ds.append(d*np.sign(n.dot(q-np.array(v))))
  ds=np.array(ds)
  A=B[F[np.array(V)[:,0]]].mean(1) if V else np.zeros((1,3))
  print(case[0],frame,'hits',len(V),'rest-area',A.min(0).round(1),A.max(0).round(1),'min,median',np.percentile(ds,[0,50]).round(3),'restMax',np.linalg.norm(P-B,axis=1).max() if frame==1 else 0,flush=True)
