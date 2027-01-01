import bpy,sys,numpy as np,runpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler,Vector
from math import radians as d
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'v37/master.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones;h=O['手掌与前臂.L']
def pos(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [f.vertices[:]for f in e.data.loop_triangles]
def local(X):
 W=np.array((R.matrix_world@B['DEF-Wrist.L'].matrix).inverted())
 return X@W[:3,:3].T+W[:3,3]*1e3
s.frame_set(149);DIG=['Index','Middle','Ring','Pinky','Thumb']
def update(q):
 for side,hx in [('L',1),('R',-1)]:
  for j,k in enumerate(DIG):
   for i,z in enumerate(q[j],1):
    if j==4:x,y,z=z
    else:x,y,z=z,0,0
    B['FK-Finger_'+k+str(i)+'.'+side].rotation_quaternion=Euler((d(x),d(y*hx),d(z*hx)),'XYZ').to_quaternion()
 bpy.context.view_layer.update()
FING=[[78,55,68],[79,56,69],[73,54,68],[81,49,58]]
TH=[[-8,0,-4],[37,0,1],[38,0,0]]
def prepare(o):
 F=faces(o);f=np.array(F)
 mesh=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 labels=[o.vertex_groups[max(v.groups,key=lambda a:a.weight).group].name.split('.')[0].replace('DEF-Finger_','')for v in mesh.vertices]
 gr={k:np.array([i for i,t in enumerate(labels) if k in t],dtype=int)for k in DIG}
 fs=[set(i) for i in F]
 def test(vis=False):
  pp=pos(o);tree=BVHTree.FromPolygons(pp.tolist(),F,all_triangles=True)
  pairs=[(a,b)for a,b in tree.overlap(tree) if a<b and fs[a].isdisjoint(fs[b])]
  if vis:
   from collections import Counter
   print(Counter(tuple(sorted([labels[F[a][0]],labels[F[b][0]]])) for a,b in pairs).most_common(5))
  return len(pairs)
 return gr,test
s.frame_set(1);X=pos(h)
apply=runpy.run_path(str(v/'apply.py'));print(apply['apply'](s));apply['key_fist'](s,149)
s.frame_set(1);print('Repro',np.max(np.linalg.norm(X-pos(h),axis=1)),h.modifiers[-2].factor)
oo=[O['手掌与前臂.'+side]for side in 'LR']
test=[prepare(o)[1]for o in oo]
for f in [137,149,161,169,25,85,123]+[f for f in range(127,161) if f not in (137,149)]:
 s.frame_set(f);P=[a()for a in test]
 print('F',f,'hits',P,h.modifiers[-2].factor,flush=True)
 if f==149:
  test[0](True)

