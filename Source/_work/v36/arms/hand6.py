exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().split("if __name__")[0])
def key(thumb):
 pose(68,52,51,thumb=thumb)
 for fc in R.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  if 'FK-Finger_' not in fc.data_path or not fc.data_path.endswith('rotation_quaternion'):continue
  name=fc.data_path.split('"')[1]
  for k in fc.keyframe_points:
   if k.co.x==149:k.co.y=R.pose.bones[name].rotation_quaternion[fc.array_index];fc.update();break
 for fr in range(137,162):
  s.frame_set(fr)
  print('Transition',fr,[test(o)for o in objs],flush=True)

key((-8,5,30,0,42))
s.frame_set(149)
key((-8,-5,30,0,42))
