exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().split("if __name__")[0])
pose(68,52,51)
print('Finger target',*[np.round(np.array(R.pose.bones['DEF-Finger_'+k+'.L'].head)*1000,1) for k in ['Index2','Index3','Middle2','Middle3']],flush=True)
for a in [-8,-3,2,7,10]:
 for b in [-15,-5,5,12]:
  for c in [30,40,50]:
   th=(a,b,c,0,42)
   pose(68,52,51,thumb=th)
   p=R.pose.bones['DEF-Finger_Thumb3.L'].tail
   n=test(objs[0])
   if n<6:print('Pose',th,np.round(np.array(p)*1000,1),n,flush=True)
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

key((10,21,19,7,20))
