import bpy, numpy as np,sys,json,runpy,collections,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'draft.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
O=s.objects;R=O['RIG_FEMEND'];view=bpy.context.view_layer
names=['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 钴蓝','31 · 侧裙','31 · 挂颈内裙','31 · 下摆']
objs=[next(o for o in O if o.name.startswith(n)) for n in names]
def read(o):
 a=o.evaluated_get(dg)
 x=np.empty((len(a.data.vertices),3),'f');a.data.vertices.foreach_get('co',x.ravel())
 W=np.array(a.matrix_world);return ((x@W[:3,:3].T+W[:3,3])*1000.).astype(float)
out={}
for t in [1,345,369,337,351,361,379]+[f for f in range(325,386) if f not in [345,369,337,351,361,379]]:
 s.frame_set(t);view.update();dg=bpy.context.evaluated_depsgraph_get()
 X=[read(o) for o in objs]
 if t==1:
  A=X;F=[np.array([l.vertices[:] for l in o.evaluated_get(dg).data.loop_triangles]) for o in objs]
  for o in objs:print(o.name,len(o.data.vertices),[m.name for m in o.modifiers],[(g.name) for g in o.vertex_groups])
  for i in [0,2]:
   print('WEIGHTS',i)
   for z in range(460,541,5):
    inds=np.where((abs(X[i][:,2]-z)<2.5)&(X[i][:,0]>0))[0]
    if len(inds):
     k=inds[0];print(z,len(inds),k,X[i][k].round(),[(objs[i].vertex_groups[g.group].name,round(g.weight,3)) for g in objs[i].data.vertices[k].groups])
 B=[BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True) for x,f in zip(X,F)]
 result={}
 for i in [0,1]:
  for j in range(2,8):
   pairs=B[i].overlap(B[j])
   if pairs:
    a,b=np.array(pairs).T
    u=X[i][np.unique(F[i][a])]
    result[f'{i}x{j}']=[len(pairs),u.min(0).round().tolist(),u.max(0).round().tolist()]
 out[t]=result
 print(t,result,flush=True)
(p/'legs.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')

