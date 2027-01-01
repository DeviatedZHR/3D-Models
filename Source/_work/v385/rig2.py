exec((__import__('pathlib').Path(__file__).parent/'rigprobe.py').read_text('utf8').split('obj={}')[0])
s.frame_set(25);bpy.context.view_layer.update()
ob={}
for h in ['L','R']:
 o=next(o for o in s.objects if o.name.startswith('31 · 皮鞋.'+h+' · 鞋底'))
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 ob[h]=np.array([ev.matrix_world@v.co for v in ev.data.vertices])
np.savez(p/'shoe.npz',**ob)
for n in ['FK-HNG-Head','POLE-P-UpperArm.L','P-IK-Wrist.L','P-IK-Foot.L','POLE-P-Thigh.L','FK-Shoulder.L','ShoulderStickyTarget.L','IK-M-UpperArm.L','IK-M-Forearm.L','IK-M-Knee.L','IK-M-Thigh.L','TORSO-Spine','FK-Shoulder.R','FK-Head']:
 k=B[n]
 print(n,k.rotation_mode,[(c.type,c.influence,[(t.subtarget,t.weight) for t in getattr(c,'targets',[])],getattr(c,'pole_angle',0),getattr(c,'pole_subtarget',None))for c in k.constraints])

