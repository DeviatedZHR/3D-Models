def sole_support(s):
 import json
 from pathlib import Path
 r=s.objects['RIG_FEMEND'];a=r.animation_data.action;old=s.frame_current
 if r.get('39.5 · 鞋底接触',0):return
 C={(c.data_path,c.array_index):c for l in a.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves if 'IK-Foot.' in c.data_path}
 def S(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
 if not C:return
 for h,side in enumerate('LR'):
  read=lambda prop,n:np.stack([[C['pose.bones["IK-Foot.'+side+'"].'+prop,i].evaluate(t)for i in range(n)] for t in range(884,1102)])
  orig=read('location',3)
  q=read('rotation_quaternion',4)
  F=np.arange(884,1102);l=orig.copy()
  # Heel contact corrections from mesh support samples. The 14_31 to HOLD bridge
  # transfers the load to one foot before the other changes stance width.
  lift=np.pad(np.asarray(STEP_Z_MM[h],float),(0,0))
  l[:,1]-=lift*.001
  w=S((F-1077)/14) if h else S((F-1092)/9)
  m=F<=1091 if h else F>=1092
  if h:
   # Do not cut between CMU and HOLD with an instantaneous stance-width change.
   l[m]+=w[m,None]*(orig[208]-orig[207]+np.array([0.,orig[207,1]-orig[208,1],0.]))
   q[m]+=(q[208]*np.sign(q[208].dot(q[207]))-q[207])*w[m,None]
  else:
   l[m]=w[m,None]*l[m]+(1-w[m,None])*l[207]
   l[m,1]-=.054*w[m]*(1-w[m])
   q[m]=w[m,None]*q[m]+(1-w[m,None])*q[207]*np.sign(q[208].dot(q[207]))
  q/=np.linalg.norm(q,axis=1,keepdims=True)
  for name,arr in [('location',l),('rotation_quaternion',q)]:
   for j in range(arr.shape[1]):
    c=C['pose.bones["IK-Foot.'+side+'"].'+name,j];pt=c.keyframe_points
    x=np.empty((len(pt),2),'f');pt.foreach_get('co',x.ravel());frame=x[:,0].astype(int)
    sel=(frame>=884)&(frame<=1101)
    if sel.sum()!=len(F):raise ValueError('Expected master action with all 884–1101 samples.')
    x[sel,1]=arr[:,j]
    pt.foreach_set('co',x.ravel());c.update()
 slot=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=a;r.animation_data.action_slot=slot;r.update_tag()
 r['39.5 · 鞋底接触']=1
 s.frame_set(old);bpy.context.view_layer.update()

