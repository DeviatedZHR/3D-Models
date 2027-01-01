from pathlib import Path
__file__=str(Path("V61/Tools/adapt61.py").resolve())
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
print('body',s.render.fps,s.frame_start,s.frame_end)
for n in ks.pose.bones:
 if n.name.startswith('DEF-') and not any(c in n.name for c in ('Finger','Middle','Index','Pinky','Ring','Thumb')):
  print(n.name,n.parent.name if n.parent else '--',np.round(np.array(n.bone.head_local),3),np.round(np.array(n.bone.tail_local),3))
print('groups',[n.name for n in bpy.data.node_groups if n.name.startswith(('V60','Q1'))])
print('ribbon tracks',[(n.name,n.is_solo,n.mute) for n in bpy.data.node_groups['V60 · 丝带惯性 0948'].animation_data.nla_tracks])
print('channels',[(n.name,n.mute,n.strips[0].frame_start,n.strips[0].frame_end) for n in ks.animation_data.nla_tracks][-10:])
print('current',s.frame_current,flush=True)
t=time.time()
for f in range(4400,4440):
 s.frame_set(f)
 e=evaluate(ks)
 if f==4400:
  print('matrices',np.array(carrier.matrix_world),np.array(e.matrix_world))
  for name in ('DEF-Head','DEF-Hips','DEF-Spine','DEF-Chest','DEF-UpperArm.L','DEF-Thigh.L','V36-Wing-U.L'):
   if name in e.pose.bones:
    v=e.pose.bones[name]
    print(name,np.round(np.asarray(v.matrix@v.bone.matrix_local.inverted()),4))
print('time per frame',(time.time()-t)/40)
