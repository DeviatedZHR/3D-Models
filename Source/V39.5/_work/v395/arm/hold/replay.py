"""Optional exact replay of the recorded wrist curves, independent of subsequent hand/adapt.py development."""
from pathlib import Path
import sys
p=Path(__file__).resolve().parent
def replay_wrist(s,name):
 r=s.objects['RIG_FEMEND'];ac=r.animation_data.action;slot=r.animation_data.action_slot
 A=json.loads((p/('hands_'+name+'.json')).read_text('utf8'))
 for k,c in keys(ac).items():
  if str(k) not in A:continue
  x=np.array(A[str(k)],'f')
  assert len(c.keyframe_points)==len(x)
  c.keyframe_points.foreach_set('co',x.ravel());c.update()
 r.animation_data.action=None;r.animation_data.action=ac;r.animation_data.action_slot=slot;r.update_tag()
 bpy.context.view_layer.update()
 return {'source':'hands_'+name+'.json'}
src=(p/'run.py').read_text('utf8')
needle="module('hand/adapt')['apply'](s,first,last,recalc=True)"
assert src.count(needle)==1
exec(src.replace(needle,'replay_wrist(s,name)'),globals())
