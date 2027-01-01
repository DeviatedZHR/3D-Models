"""Adaptive clavicle follow. Gate with measured contacts in B, then soften angular release ahead and behind contact.
The original IK wrist, pole and stretch settings are retained. Meter space and 24 Hz.
"""
import bpy,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
def apply(s,start=None,end=None,report=None):
 old=s.frame_current;rig=s.objects['RIG_FEMEND'];B=rig.pose.bones;ac=rig.animation_data.action
 ctrl=B['Properties_Character_Human']
 sel=lambda n:next(o for o in s.objects if o.name.startswith(n))
 hair=sel('银发 · 11 主体');collar=sel('31 · 肩部翻领')
 bag=next(bg for l in ac.layers for st in l.strips for bg in st.channelbags if any('IK-Wrist.L'in c.data_path for c in bg.fcurves))
 a=int(start if start!=None else max(701,ac.frame_range[0]));b=int(end if end!=None else min(1276,ac.frame_range[1]))
 t=np.arange(a,b+1);log={};D=bpy.context.evaluated_depsgraph_get()
 faces={}
 def wt(o,inv):
  e=o.evaluated_get(D);N=len(e.data.vertices);X=np.empty((N,3),'f')
  e.data.vertices.foreach_get('co',X.ravel());M=np.array(inv@e.matrix_world)
  if o.name not in faces:
   tr=e.data.loop_triangles;F=np.empty((len(tr),3),'i');tr.foreach_get('vertices',F.ravel());faces[o.name]=F.tolist()
  Y=X@M[:3,:3].T+M[:3,3]
  return BVHTree.FromPolygons(Y.tolist(),faces[o.name],all_triangles=True)
 for h in 'LR':
  channel='ShoulderSticky.'+h;prop=ctrl.path_from_id()+'["'+channel+'"]'
  if any(c.data_path==prop for c in bag.fcurves):continue
  wrist=next(c for c in bag.fcurves if c.data_path=='pose.bones["IK-Wrist.'+h+'"].location'and c.array_index==1)
  # Broad phase, followed by shoulder elevation in the target skeleton and real mesh overlap.
  sleeve=sel('31 · 连肩长袖.'+h);z=np.zeros(len(t));scan={}
  for i,f in enumerate(t):
   if -wrist.evaluate(float(f))<.24:continue
   s.frame_set(int(f));q=B['UpperArm.'+h];Q=B['Shoulder.'+h]
   height=(B['Wrist.'+h].head-Q.head).z
   if height<-.07:continue
   H=BVHTree.FromObject(hair,D);inv=hair.evaluated_get(D).matrix_world.inverted()
   count=len(H.overlap(wt(sleeve,inv)))
   J=wt(collar,inv)
   cl=len(H.overlap(J))
   elev=(Q.tail-Q.head).normalized().z
   # Proxy pressure calibrated by shoulder sweep; reduce only the side elevated into its local hair envelope.
   if count or cl and elev>.24:
    xi=np.clip((elev-.53)/.36,0,1)
    near=np.clip(1-abs(B['Wrist.'+h].head.x-Q.head.x)/.32,0.,1.)
    z[i]=np.clip((.42+.315*xi+.16*near+.065*np.clip(count/150.,0,1)),0,.955)
    if count:z[i]=max(.72,z[i])
   scan[int(f)]=[round(float(height),4),round(float(elev),4),count,cl,round(float(z[i]),4)]
  if z.max()==0:continue
  # Smooth upper envelope. Vertex velocity and contact onset stay continuous.
  wave=np.zeros_like(z)
  for shift in range(-4,5):
   off=np.arange(len(z))-shift
   weight=.5+.5*np.cos(np.pi*shift/5)
   wave=np.maximum(wave,z[off.clip(0,len(z)-1)]*weight*((off>=0)&(off<len(z))))
  gain=1.-np.convolve(np.pad(wave,2,mode='edge'),[.075,.22,.41,.22,.075],mode='valid')
  fc=bag.fcurves.new(prop,index=0);fc.keyframe_points.add(len(t));fc.keyframe_points.foreach_set('co',np.c_[t,gain].astype('f').ravel())
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
  fc.update();log[h]={'scan':scan,'keyed':{int(f):round(float(k),6) for f,k in zip(t,gain)if k<.999999}}
 slot=rig.animation_data.action_slot;rig.animation_data.action=None;rig.animation_data.action=ac;rig.animation_data.action_slot=slot;rig.update_tag();s.frame_set(old)
 if report:Path(report).write_text(json.dumps(log,indent=1),'utf8')
 return {h:[min(log[h]['keyed']),max(log[h]['keyed']),min(log[h]['keyed'].values())]for h in log}
