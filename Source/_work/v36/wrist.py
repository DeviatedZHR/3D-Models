import bpy,numpy as np,sys,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v/'draft.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s
def ev(o):
 a=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 x=np.empty((len(a.data.vertices),3),'f');a.data.vertices.foreach_get('co',x.ravel());W=np.array(a.matrix_world)
 return ((x@W[:3,:3].T+W[:3,3])*1000.)
def faces(o):
 a=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.loop_triangles
 ix=np.empty((len(a),3),'i');a.foreach_get('vertices',ix.ravel())
 return ix.tolist()
SS=[s.objects['31 · 白色内袖.'+q]for q in 'LR'];HH=[s.objects['手掌与前臂.'+q]for q in 'LR']
def step(a,b,z):
 t=np.clip((z-a)/(b-a),0,1);return t*t*(3-2*t)
s.frame_set(1)
F=[faces(o)for o in SS];H=[faces(o)for o in HH];X=[ev(o)for o in SS]
oo=[]
for i,o in enumerate(SS):
 o.vertex_groups.clear()
 for k in ('V36-Rigid-Forearm_2.','DEF-Forearm_2.','DEF-Wrist.','DEF-Forearm_1.'):
  a=o.copy();a.data=o.data.copy();s.collection.objects.link(a)
  a.vertex_groups.new(name=k+'LR'[i]).add(list(range(len(o.data.vertices))),1.,'REPLACE')
  oo.append(a)
bpy.context.view_layer.update()
XX=np.array([ev(o)for o in oo],dtype=object) if False else [ev(o)for o in oo]
res={}
for f in [1,55,73,85,97,109,123,137,149,161,169,191,205,25]:
 s.frame_set(f)
 for i,o in enumerate(SS):
  tree=BVHTree.FromPolygons(ev(HH[i]).tolist(),H[i],all_triangles=True)
  xs=X[i];x,y,z=xs.T
  e=.67555*(abs(x)-267.72)-.0347*(y-30.29)-.73658*(z-1147.43)
  r,d,w,u=[ev(a)-xx+xs for a,xx in zip(oo[4*i:4*i+4],XX[4*i:4*i+4])]
  for j,a in enumerate([r,d,d+(u-d)*step(205,130,e[:,None])*.55]):
   for lo,hi in ((183,239),(133,213),(185,217),(167,224)):
    for t in [0,.12,.28,.48,.7,.9]:
     q=a+(w-a)*step(lo,hi,e[:,None])*t;mesh=BVHTree.FromPolygons(q.tolist(),F[i],all_triangles=True)
     h=len(tree.overlap(mesh));res.setdefault(str((j,lo,hi,t)),[]).append(h)
print('best',sorted(((sum(w),k,max(w))for k,w in res.items()))[:9]);print('actual',res['(0, 183, 239, 0.12)'])
(v/'wrist.json').write_text(json.dumps(res),'utf8')