import bpy,numpy as np
from pathlib import Path
p=Path('D:/model/V59/Blender/基石少女-V59-U1.blend')
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(354)
ks=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
a=[b for b in ks.pose.bones if b.name.startswith('Hair_')]
for b in a[:15]+a[-3:]:
 print(b.name,b.rotation_mode,b.parent.name if b.parent else '',[c.type for c in b.constraints],np.round(b.bone.head_local,3),np.round(b.bone.tail_local,3))
ad=ks.animation_data
print('anim',ad.action, [x.data_path for x in ad.drivers if 'Hair_' in x.data_path][:6])
for t in ad.nla_tracks:
 for st in t.strips:
  if st.action.layers:
   paths=[f.data_path for f in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves if 'Hair_' in f.data_path]
   if paths:print('keys',t.name,st.frame_start,st.frame_end,st.extrapolation,len(paths),paths[0])
for j in [354,4350,4402,4502,4689,4731,4877]:
 s.frame_set(j)
 m=ks.pose.bones['DEF-Head']
 p=ks.matrix_world@m.matrix@m.bone.matrix_local.inverted()
 print(j,'len rot,sqrt vec',np.linalg.norm(np.array([b.rotation_quaternion for b in a])[:,1:]),'head',np.round(np.degrees(p.to_euler('XYZ')),3),np.round(p.translation,3))
