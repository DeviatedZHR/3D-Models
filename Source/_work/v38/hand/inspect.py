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
print(h,len(h.data.vertices),len(pos(h)),len(faces(h)),h.data.shape_keys,list(h.vertex_groups))
print("MOD",[(q.name,q.type,q.show_viewport,getattr(q,'use_deform_preserve_volume',None)) for q in h.modifiers])
print('Wrists',[(b.name,b.parent and b.parent.name) for b in B if 'Wrist' in b.name and b.name.endswith('.L')])
for i in [1,137,149,161,169]:
 s.frame_set(i);print(i)
 for j in ['DEF-Wrist','DEF-Forearm_2','FK-Wrist','IK-Wrist']:
  if not B.get(j+'.L'):continue
  q=B[j+'.L'];print(j,np.round(q.vector,4),np.round(np.degrees(tuple(q.matrix_basis.to_euler())),2),np.round(np.degrees(tuple((q.parent.matrix.inverted()@q.matrix).to_euler())),2))
 t=[[B['DEF-Finger_'+j+str(k)+'.L'] for k in (1,2,3)] for j in ('Index','Middle','Ring','Pinky','Thumb')]
 for q in t:print(q[0].name,local(np.array([R.matrix_world@b.head for b in q]+[R.matrix_world@q[-1].tail])*1000).round(1).tolist())
 print('CO',len(pos(h)))
