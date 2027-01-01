"""World-space contact correction for V39.5. All controls are additive to the loaded clip."""
from pathlib import Path
import runpy,numpy as np,bpy
from mathutils import Quaternion,Matrix
p=Path(__file__).resolve().parent
def anim(s,t0,Q):
 r=s.objects['RIG_FEMEND'];B=r.pose.bones;ac=r.animation_data.action;old=s.frame_current;s.frame_set(t0)
 cs={(c.data_path,c.array_index):c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves}
 def edit(k,n,data):
  b=B.get(k)
  if not b or (b.path_from_id(n),0)not in cs:return
  chan=[cs[(b.path_from_id(n),a)] for a in range(4 if n=='rotation_quaternion'else 3)]
  L=[]
  for c in chan:
   pt=c.keyframe_points;A=np.empty((len(pt),2),'f');pt.foreach_get('co',A.ravel());L.append(A)
  X=np.stack(L,1)
  for u in X:
   t=int(round(u[0,0]))-t0
   if 0<=t<len(data):
    if n=='location':u[:,1]+=data[t]
    elif data[t] is not None:u[:,1]=tuple(data[t]@Quaternion(u[:,1]))
  for j,c in enumerate(chan):
   c.keyframe_points.foreach_set('co',np.ascontiguousarray(X[:,j]).ravel());c.update()
 for i,h in enumerate('LR'):
  w=B['IK-Wrist.'+h];K=np.linalg.inv((np.array(w.matrix)@np.linalg.inv(np.array(w.matrix_basis)))[:3,:3]);q=Matrix(K.tolist()).to_quaternion()
  edit(w.name,'location',Q[:,i,:3]@K.T*.001)
  rotations=[]
  for v in Q[:,i,3:6]:
   a=np.linalg.norm(v)
   rotations.append((q@Quaternion(v/a,a)@q.inverted()).normalized()if a>1.e-6 else None)
  edit(w.name,'rotation_quaternion',rotations)
  for name,coef in [('Index',.89),('Middle',1.),('Ring',1.08),('Pinky',1.15)]:
   for j,factor in enumerate([.76,.78,.42],1):
    edit('FK-Finger_'+name+str(j)+'.'+h,'rotation_quaternion',[Quaternion((1,0,0),a*coef*factor) if a>1.e-6 else None for a in Q[:,i,6]])
 sl=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=ac;r.animation_data.action_slot=sl;r.update_tag();s.frame_set(old);bpy.context.view_layer.update()
def apply(s,start,end,cache=None):
 if cache is None:
  d=runpy.run_path(str(p/'sample.py'))['capture'](s,start,end)
  Q,S,T=runpy.run_path(str(p/'solve.py'))['solve'](d)
 else:
  Q=np.load(cache)['q']
  assert len(Q)==end-start+1
 anim(s,start,Q)
 return {'peak_wrist_translation_mm':np.linalg.norm(Q[:,:,:3],axis=-1).max(0).tolist(),'peak_wrist_rotation_deg':np.degrees(np.linalg.norm(Q[:,:,3:6],axis=-1).max(0)).tolist(),'curl_unit_degrees':np.degrees(Q[:,:,6]).max(0).tolist()}
