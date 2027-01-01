import bpy
from mathutils import Vector
def apply(s):
 old=s.frame_current;s.frame_set(1)
 rig=s.objects['RIG_FEMEND'];U=rig.pose.bones
 d={'IK-Wrist.L':(.074,-.038,0.),'POLE-UpperArm.L':(.068,.054,0.)}
 basis={n:U[n].rotation_quaternion.to_matrix()@U[n].matrix.to_3x3().normalized().transposed() for n in d}
 tracks={n:[f for l in rig.animation_data.action.layers for strip in l.strips for bg in strip.channelbags for f in bg.fcurves if f.data_path=='pose.bones["'+n+'"].location'] for n in d}
 factors={822:1.,827:.43,845:.4,849:1.}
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
