import bpy,numpy as np
from mathutils import Matrix,Quaternion
from pathlib import Path
p=Path(__file__).resolve().parent
def apply(s):
 D=np.load(p/'flat.npy');r=s.objects['RIG_FEMEND'];B=r.pose.bones;ac=r.animation_data.action;old=s.frame_current;s.frame_set(1000)
 cs={(c.data_path,c.array_index):c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves}
 for i,h in enumerate('LR'):
  w=B['IK-Wrist.'+h]
  K=np.linalg.inv((np.array(w.matrix)@np.linalg.inv(np.array(w.matrix_basis)))[:3,:3])
  vs=[]
  for channel,dim in [('location',3),('rotation_quaternion',4)]:
   for a in range(dim):
    c=cs[w.path_from_id(channel),a];vs.append(c)
  arr=[]
  for c in vs:
   A=np.empty((len(c.keyframe_points),2),'f');c.keyframe_points.foreach_get('co',A.ravel());arr.append(A)
  X=np.stack(arr,1)
  for u in X:
   t=int(u[0,0])
   if not 930<t<1038:continue
   deg,x,z,g=D[t-930,i]
   if deg<=0:continue
   q=Matrix(K.tolist()).to_quaternion();h0=Quaternion((1,0,0),-z)@Quaternion((0,0,1),x)
   u[3:,1]=tuple(q@h0@q.inverted()@Quaternion(u[3:,1])@Quaternion((0,1,0),np.radians(deg*(1-2*i))))
  for j,c in enumerate(vs):
   c.keyframe_points.foreach_set('co',np.ascontiguousarray(X[:,j]).ravel());c.update()
 sl=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=ac;r.animation_data.action_slot=sl;r.update_tag()
 s.frame_set(old);bpy.context.view_layer.update()
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(p.parent/'D.blend'),load_ui=False,use_scripts=False);s=min(bpy.data.scenes,key=lambda c:c.name);bpy.context.window.scene=s
 apply(s);s.frame_set(1000);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'testflat.blend'),relative_remap=False,compress=True)
