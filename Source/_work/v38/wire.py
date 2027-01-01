import sys,bpy,json,math,hashlib,numpy as np,runpy,os
from mathutils import Vector,Matrix,Euler,Quaternion
from math import radians as d,sin,cos
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1);return s
def at(i):
 s.frame_set(i);bpy.context.view_layer.update()
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def save(n,D):(v/(n+'.json')).write_text(json.dumps(D,ensure_ascii=False,indent=1,default=float),'utf8')
def mod(n):return runpy.run_path(str(v/(n+'.py')))

Q={}
for name,file in [('old',v.parent/'v37/master.blend'),('final',v/'release.blend')]:
 s=load(file);o=sel('35 · 肩缝');edges=np.array([e.vertices[:] for e in o.data.edges])
 ids={148,153};assert sorted(edges[289])==[148,153]
 for i in range(3):
  ids.update(edges[np.isin(edges,list(ids)).any(axis=1)].reshape(-1).tolist())
 I=edges[np.isin(edges,list(ids)).all(axis=1)]
 for f in (1,70,85,385):
  at(f);xyz=P(o);mid=xyz[edges[289]].mean(axis=0)
  pts=(xyz-mid)@np.array([[1,0],[0,.8],[0,-.6]])
  Q[name+str(f)]={'length':np.linalg.norm(xyz[148]-xyz[153]),'pair':pts[edges[289]].ravel().tolist(),'lines':pts[I].reshape(-1,4).tolist(),'vertices':xyz[list(sorted(ids))].tolist(),'ids':sorted(ids),'edges':I.tolist()}
save('wire',Q)
