from pathlib import Path
import bpy,sys,numpy as np,json,time
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]; P=R.parent;U=R/'Temp';A=R/'Audit'
C=bpy.context;B=bpy.data
def load():
 bpy.ops.wm.open_mainfile(filepath=str(next((P/'V53.6/Blender').glob('*.blend'))),load_ui=False)
 sc=next(s for s in B.scenes if s.get('trial')=='U1')
 C.window.scene=sc;sc.frame_set(0);C.view_layer.update()
 a=next(o for o in sc.objects if o.type=='ARMATURE')
 return sc,a
sc,a=load()
print(a.matrix_world,a.name);print(a.animation_data.action.name,len(a.animation_data.drivers),len(a.animation_data.nla_tracks))
act=a.animation_data.action
print('action',len(act.layers),len(act.slots),len(act.layers[0].strips[0].channelbag(a.animation_data.action_slot).fcurves))
for p in a.pose.bones:
 if p.name.startswith('DEF-Finger') and 'Index' not in p.name:continue
 print(p.name,p.parent and p.parent.name,p.rotation_mode,p.bone.use_inherit_rotation,p.bone.use_local_location,p.bone.inherit_scale,[(c.type,c.name)for c in p.constraints])
for f in [0,37,130,160,171]:
 sc.frame_set(f);C.view_layer.update()
 print(f,[(p.name, tuple(round(v*1000,2)for v in p.location),round(p.matrix_basis.to_quaternion().angle,3)) for p in a.pose.bones if (p.location.length>.0001 or p.matrix_basis.to_quaternion().angle>.01) and not p.name.startswith('DEF-Finger')][:34])
