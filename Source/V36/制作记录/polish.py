import bpy,sys,runpy,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda a:a.name);bpy.context.window.scene=s
R=s.objects['RIG_FEMEND']
act=R.animation_data.action
curves=[c for c in act.layers[0].strips[0].channelbags[0].fcurves if 'FK-Finger_' in c.data_path]
def sample():return np.array([[fc.evaluate(i) for fc in curves] for i in range(1,386)])
q=sample()
data=[[(k.co[:],k.handle_left[:],k.handle_right[:])for k in fc.keyframe_points]for fc in curves]
runpy.run_path(str(p/'arms/grip.py'))['apply'](s)
for fc,src in zip(curves,data):
 for k,orig in zip(fc.keyframe_points,src):
  if k.co.x!=149:continue
  k.handle_left_type='FREE';k.handle_right_type='FREE'
 for k,(c,l,r)in zip(fc.keyframe_points,src):
  if k.co.x==149:continue
  k.handle_left_type='FREE';k.handle_right_type='FREE';k.handle_left=l;k.handle_right=r
 fc.update()
changes=np.where(np.max(abs(q-sample()),axis=1)>1e-7)[0]+1
print(changes,flush=True)
assert min(changes)>=138 and max(changes)<=160
act.update_tag();s.frame_set(1)
(p/'adjustment.json').write_text(json.dumps(dict(curves=len(curves),frames=changes.tolist(),action=act.name),ensure_ascii=False),'utf8')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'candidate.blend'),compress=True,relative_remap=False)