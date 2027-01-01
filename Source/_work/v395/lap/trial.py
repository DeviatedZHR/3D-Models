"""Soft contact mode measuring the horizontal opening of the heel pair in pelvis space."""
import numpy as np,bpy
def ramp(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3.-2.*t)
def apply(s):
 sole_support(s)
 old=s.frame_current;s.frame_set(1);r=s.objects['RIG_FEMEND'];ctrl=s.objects['38.5 · 服装屈髋映射']
 name='39.5 · 右侧跨步 · 裙片侧张'
 for n in ('挂颈内裙','侧裙','钴蓝','下摆'):
  o=next(o for o in s.objects if o.name.startswith('31 · '+n))
  if name in o.data.shape_keys.key_blocks:continue
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
  e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);x,y,z=1000*(X@M[:3,:3].T+M[:3,3]).T
  V=np.empty((len(o.data.vertices),3),'f');o.data.shape_keys.key_blocks[0].data.foreach_get('co',V.ravel())
  amp=ramp(x,-73,-170)*ramp(z,1022,859)*ramp(y,108,25)
  D=np.c_[-amp*27,-amp*8,amp*3]
  k=o.shape_key_add(name=name,from_mix=False)
  k.data.foreach_set('co',np.ascontiguousarray(V+.001*D@np.linalg.inv(M[:3,:3]).T,'f').ravel())
  d=k.driver_add('value').driver
  for j,side in enumerate('LR'):
   v=d.variables.new();v.type='SINGLE_PROP';v.name='x'+str(j);v.targets[0].id=r;v.targets[0].data_path='pose.bones["IK-Foot.'+side+'"].head[0]'
  d.type='SCRIPTED';t='min(1,max(0,(x0-x1-.313)/.188))';d.expression=f'{t}*{t}*(3-2*{t}) if frame>=701 else 0';assert d.is_simple_expression
  o.data.shape_keys.update_tag();o.data.update()
 s.frame_set(old);bpy.context.view_layer.update()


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


STEP_Z_MM=[[0.2, 0.17, 0.126, 0.247, 0.49, 0.772, 1.084, 1.418, 1.763, 2.107, 2.437, 2.742, 3.01, 3.232, 3.399, 3.505, 3.542, 2.905, 2.198, 1.866, 1.282, 0.834, 0.473, 0.327, 0.374, 0.32, 0.161, 0.132, 0.2, 0.244, 0.288, 0.281, 0.251, 0.215, 0.188, 0.128, 0.241, 0.348, 0.225, 0.421, 0.3, 0.332, 0.313, 0.254, 0.11, 0.125, 0.149, 0.17, 0.178, 0.198, 0.203, 0.209, 0.189, 0.195, 0.187, 0.21, 0.194, 0.202, 0.196, 0.216, 0.242, 0.242, 0.251, 0.236, 0.229, 0.193, 0.251, 0.24, 0.227, 0.273, 0.28, 0.274, 0.273, 0.289, 0.301, 0.3, 0.296, 0.292, 0.288, 0.285, 0.283, 0.283, 0.29, 0.308, 0.289, 0.282, 0.266, 0.272, 0.243, 0.329, 0.324, 0.317, 0.34, 0.323, 0.319, 0.333, 0.298, 0.293, 0.291, 0.28, 0.287, 0.286, 0.297, 0.286, 0.288, 0.297, 0.289, 0.309, 0.301, 0.309, 0.303, 0.303, 0.3, 0.308, 0.31, 0.313, 0.307, 0.304, 0.298, 0.296, 0.299, 0.3, 0.295, 0.297, 0.3, 0.309, 0.293, 0.295, 0.288, 0.29, 0.301, 0.308, 0.311, 0.3, 0.285, 0.301, 0.28, 0.285, 0.289, 0.3, 0.317, 0.337, 0.373, 0.436, 0.482, 0.499, 0.541, 0.553, 0.505, 0.492, 0.438, 0.482, 0.503, 0.552, 0.552, 0.544, 0.514, 0.53, 0.516, 0.437, 0.458, 0.456, 0.512, 0.513, 0.455, 0.466, 0.517, 0.262, 0.327, 0.344, 0.33, 0.271, 0.268, 0.267, 0.253, 0.279, 0.278, 0.253, 0.218, 0.174, 0.113, 0.43, 0.691, 1.126, 1.49, 1.7, 1.647, 1.631, 2.591, 3.222, 3.847, 4.243, 4.193, 4.049, 3.822, 3.519, 3.156, 2.744, 2.303, 1.851, 1.41, 0.998, 0.633, 0.326, 0.117, 0.167, 0.201, 0.214, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.924, 1.807, 0.696, 2.08, 3.5, 5.0, 7.0, 6.0, 4.0, 2.6, 0.688, 0.797, 0.873, 1.048, 1.1, 1.162, 1.079, 0.952, 0.826, 0.716, 0.506, 0.335, 0.229, 0.321, 0.141, 0.278, 0.269, 0.375, 0.518, 0.738, 0.835, 0.948, 1.051, 1.084, 1.156, 1.181, 1.208, 1.149, 1.195, 1.142, 1.182, 1.137, 1.21, 1.213, 1.249, 1.24, 1.14, 1.176, 1.115, 1.062, 0.911, 1.091, 1.031, 0.975, 1.118, 1.152, 1.141, 1.147, 1.209, 1.239, 1.218, 1.168, 1.102, 1.034, 0.975, 0.934, 0.919, 0.93, 0.975, 0.908, 0.871, 0.812, 0.827, 0.717, 1.014, 0.987, 0.949, 1.008, 0.951, 0.931, 0.967, 0.871, 0.853, 0.851, 0.821, 0.841, 0.836, 0.864, 0.831, 0.843, 0.869, 0.842, 0.894, 0.878, 0.908, 0.901, 0.893, 0.884, 0.909, 0.919, 0.93, 0.914, 0.905, 0.881, 0.877, 0.876, 0.878, 0.859, 0.857, 0.871, 0.895, 0.84, 0.837, 0.812, 0.823, 0.848, 0.863, 0.881, 0.847, 0.797, 0.844, 0.772, 0.781, 0.804, 0.865, 0.953, 1.054, 1.157, 1.248, 1.312, 1.337, 1.375, 1.374, 1.331, 1.313, 1.266, 1.296, 1.307, 1.343, 1.34, 1.336, 1.297, 1.308, 1.299, 1.242, 1.246, 1.24, 1.267, 1.235, 1.134, 1.083, 1.054, 0.596, 0.629, 0.476, 0.326, 0.183, 0.179, 0.233, 0.385, 0.725, 0.891, 0.997, 1.061, 1.066, 0.958, 0.71, 0.582, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.837, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]]