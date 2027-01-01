"""Reversible garment supports. Pose test only. No mesh connectivity edits."""
from core11 import *
from mathutils import Vector,Matrix
from rig11 import levels
def support(sc):
 # Four existing drape pivots carry a shared front/back blend across layers.
 activate(sc,0);bs=rigof(sc).pose.bones;ob=ids(sc)
 bones=['Drape_946_'+str(idx)+'_1' for idx in (5,4,1,2)]
 counts={}
 for n in ['Dress','Cascade','Middle','Turn','0940']:
  o=ob[n]
  groups=[o.vertex_groups.get(b) or o.vertex_groups.new(name=b)for b in bones]
  x,y,z=morph10.coords(o.data.vertices).T
  fx=levels(.5+x/206)
  fy=levels(.5-y/247)
  w=levels((1114-z)/78)
  mix=np.column_stack([fx*fy,(1-fx)*fy,fx*(1-fy),(1-fx)*(1-fy)])
  counts[n]=int((w>0).sum())
  for idx in np.where(w>0)[0].tolist():
   old={o.vertex_groups[g.group].name:g.weight for g in o.data.vertices[idx].groups if g.weight>0 and bs.get(o.vertex_groups[g.group].name)}
   target={n:t*(1-w[idx])for n,t in old.items()}
   for b,t in zip(bones,mix[idx]):target[b]=target.get(b,0.)+t*w[idx]
   for name,wt in target.items():
    if wt<.000005:
     if name in old:o.vertex_groups[name].remove([idx])
    else:o.vertex_groups[name].add([idx],wt,'REPLACE')
 # Let left/right skirt supports respond to their own thigh around separate pivots.
 for f in range(110,171):
  activate(sc,f)
  for j,n in enumerate(bones):
   b=bs[n];a='L' if j%2==0 else 'R';par=bs['DEF-Spine']
   ref=bs['DEF-Thigh_1.'+a]
   M=ref.bone.matrix_local.to_3x3().normalized()
   q=(M@ref.rotation_quaternion.to_matrix()@M.transposed()).to_quaternion()
   if q.w<0:q.negate()
   front=j<2
   gain=(.96 if front else .53)
   pivot=Vector((.076 if a=='L' else -.076,-.114 if front else .088,1.053 if front else .993))
   gain*=1.-.17*float(levels(1.-abs(f-140)/10))
   R=Matrix.Identity(3).to_quaternion().slerp(q,gain).to_matrix()
   mat=b.bone.matrix_local.to_3x3().normalized()
   b.rotation_quaternion=(mat.transposed()@R@mat).to_quaternion()
   bend=abs(q.angle)
   spread=.033*(bend**1.04)
   lift=Vector((spread if a=='L' else -spread,.018*bend if not front else 0.,0.))
   b.location=mat.transposed()@((R-Matrix.Identity(3))@(b.bone.head_local-pivot)+lift)
   for key in ['location','rotation_quaternion']:b.keyframe_insert(data_path=key,frame=f,group=n)
 activate(sc,1)
 return {'controls':bones,'vertices':counts}
def clean(o):
 # Ease between the underlayer and the white dress. Preserve height and thickness.
 def fit(q):
  x,y,z=q.T
  w=levels((abs(x)-70)/46)*levels((y+25)/52)*levels((z-857)/70)*levels((1080-z)/49)*levels((195.-abs(x))/30.)
  q[:,0]-=np.sign(x)*w*3.75
  return q
 from rig11 import warp
 for n in ['0972','0973']:warp(o[n],fit)
def foot(sc):
 # Update the lower diagnostic targets after the rest-axis correction.
 old=set(x.as_pointer() for x in sc.timeline_markers)
 poses10.add(sc)
 for marker in list(sc.timeline_markers):
  if marker.as_pointer() not in old:sc.timeline_markers.remove(marker)
def stance(sc):
 # Keep both shoe soles on plane between inspection keys; no mesh cache.
 activate(sc,130);bs=rigof(sc).pose.bones
 ref={};prev={}
 for side in 'LR':
  ref[side]={}
  for nm in ['Thigh_1','Knee_1','Foot']:
   b=bs['DEF-'+nm+'.'+side];ref[side][nm]=b.bone.head_local.copy()
   prev[b.name]=b.rotation_quaternion.copy()
 for f in range(131,171):
  activate(sc,f)
  for side in 'LR':
   sign=1 if side=='L' else -1
   def blend(c):return float(levels(1.-abs(c-f)/10.))
   h,k,a=[ref[side][n]for n in ('Thigh_1','Knee_1','Foot')]
   dst=a+Vector((0,-.173*sign*blend(140)-.194*blend(160),0.))
   root=bs['DEF-Thigh_1.'+side].head-h
   try:T,K=poses10.legshape(h,k,a,dst,root)
   except AssertionError:
    u=dst-root-h;u.x=0;mx=math.hypot((k-h).y,(k-h).z)+math.hypot((a-k).y,(a-k).z)
    u.z=-math.sqrt(mx*mx-u.y*u.y-1.e-8);T,K=poses10.legshape(h,k,a,root+h+u,root)
   I=Matrix.Identity(3)
   for n,R,parent in [('Thigh_1',T,I),('Knee_1',K,T),('Foot',I,K)]:
    b=bs['DEF-'+n+'.'+side];M=b.bone.matrix_local.to_3x3().normalized()
    q=(M.transposed()@parent.transposed()@R@M).to_quaternion()
    if prev[b.name].dot(q)<0:q.negate()
    b.rotation_quaternion=q;prev[b.name]=q.copy()
    b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=b.name)
 activate(sc,1)
def sleeve(sc):
 # Share load along the flank above the fitted waist. Activate at elbow lift only.
 activate(sc,0);o=ids(sc)['0940'];m=o.data;p=morph10.coords(m.shape_keys.key_blocks[0].data)
 x,y,z=p.T
 for side,sign in [('L',1),('R',-1)]:
  w=levels((sign*x-41.)/62.)*np.exp(-((z-1175.)/82.)**2)*levels((z-998)/84.)
  key=o.shape_key_add(name='V5211 · 侧腰提拉 '+side,from_mix=False)
  q=p.copy();q[:,2]+=w*19.
  morph10.update(key.data,q)
  dr=key.driver_add('value').driver;dr.type='SCRIPTED'
  for label,bone in [('elbow','Forearm_1'),('joint','UpperArm_1')]:
   var=dr.variables.new();var.type='TRANSFORMS';var.name=label
   target=var.targets[0];target.id=rigof(sc);target.bone_target='DEF-'+bone+'.'+side
   target.transform_type='LOC_Z';target.transform_space='WORLD_SPACE'
  dr.expression='min(1,max(0,(elbow-joint+0.010)/0.17))'
 m.shape_keys.update_tag();m.update()
 activate(sc,1)
