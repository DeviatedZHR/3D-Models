import bpy
from mathutils import Vector
def apply(s):
 s.frame_set(1);bpy.context.view_layer.update()
 r=s.objects['RIG_FEMEND'];a=r.animation_data.action
 curves=[fc for l in a.layers for strip in l.strips for bag in strip.channelbags for fc in bag.fcurves]
 shifts=[]
 for side,h in [('L',1.),('R',-1.)]:
  for name in ('IK-Wrist.','POLE-UpperArm.'):
   b=r.pose.bones[name+side]
   M=b.rotation_quaternion.to_matrix()@b.matrix.to_3x3().normalized().transposed()
   for fc in curves:
    if fc.data_path!=b.path_from_id('location'):continue
    def dv(k):
     if k<=1 or 40<=k<=191 or k>=385:return 0.
     t=min(1.,(k-1)/24,(40-k)/15) if k<40 else min(1.,(k-191)/15,(385-k)/7)
     t=t*t*(3.-2.*t)
     x,y,z=(.098,-.036,.050) if k<=281 else (.078,-.025,.049)
     if k==201:x,y,z=.117,-.017,.019
     if k==369:x,y,z=.043,-.015,.032
     if name.startswith('POLE'):x*=.52;y*=.35;z*=.52
     return (M@Vector((x*h,y,z)))[fc.array_index]*t
    samples=[fc.evaluate(t) for t in range(55,192)]
    keys=list(fc.keyframe_points)
    values=[(p.co.copy(),p.handle_left.copy(),p.handle_right.copy()) for p in keys]
    for k in keys:k.handle_left_type=k.handle_right_type='FREE'
    for j,(k,(co,l,rr)) in enumerate(zip(keys,values)):
     t=co.x;d=dv(t)
     def slope(idx):
      q=values[max(0,min(len(keys)-1,idx))][0].x
      return (dv(q)-d)/(q-t) if q!=t else 0.
     u,v=slope(j-1),slope(j+1)
     m=2*u*v/(u+v) if u*v>0 else 0.
     k.co.y=co.y+d;k.handle_left=(l.x,l.y+d+(l.x-t)*m);k.handle_right=(rr.x,rr.y+d+(rr.x-t)*m)
    fc.update()
    assert max(abs(v-fc.evaluate(t)) for t,v in enumerate(samples,55))<1e-7
 a.update_tag();s.frame_set(1);bpy.context.view_layer.update()
 return dict(reach='rest and torso',fixed='frames 1,55–191,385')

