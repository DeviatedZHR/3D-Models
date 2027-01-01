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


def run(s):
 global H
 H=s.objects['银发 · 11 主体 / 颞侧 / 后颈'];s.frame_set(701)
 # from_mix true (all preceding keys)
 def mix(o):
  t=o.shape_key_add(name='tmp39',from_mix=True)
  P=np.empty((len(t.data),3),'f');t.data.foreach_get('co',P.ravel());o.shape_key_remove(t)
  return P*1000
 Q=mix(H);L=s.objects['银发 · 11 额角内衬'];Y=mix(L)
 print('SHELL',Q.min(0),Q.max(0),Y.min(0),Y.max(0),[x.relative_key.name[:3]for x in H.data.shape_keys.key_blocks])
 I=[s.objects[n]for n in ['31 · 肩部翻领与兜帽','31 · 立领与挂颈胸片','31 · 连肩长袖.L','31 · 连肩长袖.R','肩颈 · 挂领内侧']]
 def xyz(o):
  a=o.evaluated_get(bpy.context.evaluated_depsgraph_get());w=np.array(a.matrix_world);q=np.empty((len(a.data.vertices),3),'f');a.data.vertices.foreach_get('co',q.ravel())
  return (q@w[:3,:3].T+w[:3,3])*1000
 face=xyz(s.objects['S_actor_endminf_face_01_lod0'])
 print('face',face.min(0),face.max(0),flush=True)
 ix=[np.where(xyz(o)[:,2]>1220)[0]for o in I]
 R=[];C=[];vals=[]
 for t in range(701,1277):
  s.frame_set(t)
  M=np.array(H.matrix_world)
  R.append(M)
  Z=np.concatenate([xyz(o)[j]for o,j in zip(I,ix)])
  C.append(((Z-M[:3,3]*1000)@M[:3,:3]).astype('f'))
  vals.append([a.value for a in list(H.data.shape_keys.key_blocks)[-2:]])
 print('sampled',len(C),C[0].shape,flush=True)
 np.savez(v/'motion.npz',P=Q,F=face,Y=Y,M=np.array(R),C=np.array(C),vals=np.array(vals),E=np.array([e.vertices[:]for e in H.data.edges]),T=np.array([e.vertices[:] for e in H.data.loop_triangles]))
if __name__=='__main__':
 s=load(v/'base.blend'); run(s)
