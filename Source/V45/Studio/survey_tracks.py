from pathlib import Path
import sys, json, bpy, numpy as np
p=Path(__file__).resolve().parent
base=p.parents[1]/'V44'
for game in [True,False]:
 master=next(base.glob('*'+('游戏运行版'if game else '制作母版')+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 s.frame_set(1)
 r=s.objects['Keystone'if game else 'RIG_FEMEND']
 def curves(obj):
  ad=obj.animation_data
  if ad and ad.action:return [f for l in ad.action.layers for t in l.strips for b in t.channelbags for f in b.fcurves]
  return []
 for x in s.objects:
  fc=curves(x)
  if fc:print(x.name,x.animation_data.action.name,len(fc),x.animation_data.action.frame_range[:],[(f.data_path,tuple(round(f.evaluate(t),3) for t in (1,701,1397,1501)))for f in fc[:15]],'NLA',len(x.animation_data.nla_tracks),'nmod',sum(len(f.modifiers)for f in fc))
 for x in bpy.data.shape_keys:
  fc=curves(x)
  if fc:print(x.name,len(fc),x.animation_data.action.frame_range[:],[(f.data_path,tuple(round(f.evaluate(t),4) for t in (1,701,1397,1501)))for f in fc[:3]],'NLA',len(x.animation_data.nla_tracks),'nmod',sum(len(f.modifiers)for f in fc))
 for f in (1,701,1397,1501):
  s.frame_set(f)
  if not game:print('Sticky',f,r.pose.bones['Properties_Character_Human']['ShoulderSticky.L'])
  else:print('nonunit',f,[(x.name,x.rotation_mode,x.rotation_quaternion[:],x.location[:])for x in r.pose.bones if abs(x.rotation_quaternion.w-1)>.00001][:3])
 print('RIG CURVES',len(curves(r)),set(f.data_path.split('.')[-1] for f in curves(r)),set(k.interpolation for f in curves(r) for k in f.keyframe_points))
 print('MARKERS',[(x.name,x.frame)for x in s.timeline_markers if x.frame>=1276])
