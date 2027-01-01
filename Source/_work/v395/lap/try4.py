"""Source-height support and posture-driven hem for B's actor."""
from pathlib import Path
import numpy as np,bpy,runpy,json
p=Path(__file__).resolve().parent
def S(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def apply(s):
 old=s.frame_current
 r=s.objects['RIG_FEMEND'];ac=r.animation_data.action
 cs=[c for l in ac.layers for st in l.strips for g in st.channelbags for c in g.fcurves if c.data_path=='pose.bones["TORSO-Spine"].location' and c.array_index==1]
 assert len(cs)==1
 for f in cs:
  pt=f.keyframe_points;a=np.empty((len(pt),2),'f');pt.foreach_get('co',a.ravel())
  a[:,1]+= .033*S((-a[:,1]-.24)/.178)
  pt.foreach_set('co',a.ravel());f.update()
 # Calibrated load support is exerted on ankle goals only, not the pelvis or upper body.
 ref=next(a for a in bpy.data.actions if a.name.startswith('38.5 C') and a.name.endswith('/ sitidle'))
 def feet(a):
  return {(c.data_path,c.array_index):c for l in a.layers for st in l.strips for g in st.channelbags for c in g.fcurves if 'IK-Foot.' in c.data_path}
 reflegs=feet(ref)
 for k,c in feet(ac).items():
  pt=c.keyframe_points;target=np.empty((len(pt),2),'f');pt.foreach_get('co',target.ravel())
  src=target.copy();src[:,1]=reflegs[k].evaluate(720)
  mask=(target[:,0]>=884)&(target[:,0]<=1091)
  oldtrack=target[:,1].copy()
  target[mask,1]=src[mask,1]
  if 'IK-Foot.R' in k[0] and 'location' in k[0]:
   # Preserve the actor's two side steps into/out of the stool, with support locking
   # only in the chair interval. The 17-frame shot joins are not measured gait.
   T=target[:,0]
   gain=S((T-885)/4)*S((910-T)/3)+S((T-1065)/3)*S((1091-T)/4)
   if k[1]!=1:
    target[mask,1]+=(oldtrack[mask]-src[mask,1])*gain[mask]
   else:
    # Lift only when changing the support footprint across the synthetic bridge.
    hs=np.maximum(0,-oldtrack-.003)*gain
    g0=S((T-883)/17);g1=S((T-1075)/17)
    hfoot=4*.021*g0*(1-g0)+4*.048*g1*(1-g1)
    target[mask,1]-=np.maximum(hs,hfoot)[mask]
  pt.foreach_set('co',target.ravel());c.update()
 sl=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=ac;r.animation_data.action_slot=sl;r.update_tag()
 z=.425
 for o in s.objects:
  if not o.name.startswith('38 · ')or o.type!='MESH':continue
  nm=o.name.split(' · ')[1].split('.')[0]
  if nm in ('座垫','支座','银边'):o.location.z+=z-.464
  elif nm=='椅腿':o.location.z+=.5*(z-.464);o.scale.z*=1+(z-.464)/.398
  else:continue
  o.location.y-=.035
  o.location.x*=.84;o.location.y=.308+(o.location.y-.308)*.78
  o.scale.x*=.84;o.scale.y*=.78
 spans={'wave':[719,784],'bow':[813,883],'sit':[900,958],'sitidle':[965,1021],'rise':[1029,1075],'walk':[1092,1246]}
 info=runpy.run_path(str(p/'garments.py'))['adapt'](s,spans)
 ctrl=s.objects['38.5 · 服装屈髋映射']
 for fc in ctrl.animation_data.drivers:
  if 'depth' in fc.data_path:
   fc.driver.expression='max(-.335,z-g*w*w*(3-2*w)*(z+d)*.86) if frame>=701 else z'
 ctrl.update_tag()
 runpy.run_path(str(p/"hip.py"))["install"](s,ctrl,r)
 runpy.run_path(str(p/"flare.py"))["apply"](s)
 s.frame_set(old);bpy.context.view_layer.update()
 return {**info,'seat_top':z}

