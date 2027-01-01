import bpy
from mathutils import Vector
def apply(s):
 old=s.frame_current;s.frame_set(1)
 rig=s.objects['RIG_FEMEND'];U=rig.pose.bones
 d={'POLE-UpperArm.L':(.285,.03,.105),'POLE-UpperArm.R':(-.285,.03,.105)}
 basis={n:U[n].rotation_quaternion.to_matrix()@U[n].matrix.to_3x3().normalized().transposed() for n in d}
 tracks={n:[f for l in rig.animation_data.action.layers for strip in l.strips for bg in strip.channelbags for f in bg.fcurves if f.data_path=='pose.bones["'+n+'"].location'] for n in d}
 factors={930:.18,933:.50,937:.85,941:1.,950:1.,954:.85,958:.43,961:.12}
 for n in d:
  delta=basis[n]@Vector(d[n])
  assert len(tracks[n])==3
  for f in tracks[n]:
   for k in f.keyframe_points:
    t=round(k.co.x)
    if t in factors:k.co.y+=delta[f.array_index]*factors[t]
   f.update()
 s.frame_set(old)
 return dict(world_m=d,coefficients=factors)
