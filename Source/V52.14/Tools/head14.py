"""Pose samples H1, H2, H3. Preserve all curves through frame 171."""
from core14 import *
from mathutils import Vector
def apply(sc,ob):
 activate(sc,171)
 arm=rigof(sc);b=arm.pose.bones['DEF-Head'];p=b.head.copy();m=b.matrix.copy()
 print('Head',b.bone.use_connect,p,flush=True)
 hist=[]
 act=arm.animation_data.action
 for l in act.layers:
  for st in l.strips:
   for bag in st.channelbags:
    for c in bag.fcurves:
     if 'DEF-Head' in c.data_path and (c.data_path.endswith('scale') or c.data_path.endswith('location')):
      hist.append((c,[(u.handle_left.copy(),u.handle_right.copy())for u in c.keyframe_points]))
 for prop in ('location','scale'):b.keyframe_insert(data_path=prop,frame=171,group=b.name)
 result={}
 for i,a in enumerate([1,.98,.96],1):
  t=171+i;sc.frame_set(t);x=m.copy();x.translation=p+Vector((0,0,.010+(1-a)*(1.55-p.z)))
  b.matrix=x;b.scale=(a,a,a)
  for prop in ('location','scale'):b.keyframe_insert(data_path=prop,frame=t,group=b.name)
  sc.timeline_markers.new('H%d · %d%%'%(i,round(100*a)),frame=t)
 for c,v in hist:
  for j,(l,r) in enumerate(v):
   k=c.keyframe_points[j];k.handle_left_type='FREE';k.handle_right_type='FREE';k.handle_left=l;k.handle_right=r
  c.update()
 sc.frame_end=174
 for t in [171,172,173,174]:
  activate(sc,t);dg=C.evaluated_depsgraph_get()
  def world(n):
   o=ob[n].evaluated_get(dg);mat=np.array(o.matrix_world);return morph10.coords(o.data.vertices)@mat[:3,:3].T+mat[:3,3]*1000
  f=world('0010');r=world('0422');h=world('0538')
  result[t]=dict(width=float(np.ptp(f[:,0])),chin=float(f[:,2].min()),hair_top=float(h[:,2].max()),eye=float(np.ptp(r[:,0])),pivot=float(b.head.z*1000))
  print(t,result[t],flush=True)
 activate(sc,171)
 return result
