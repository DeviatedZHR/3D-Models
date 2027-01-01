from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
from collections import Counter
for o in s.objects:
 if o.type=='ARMATURE':
  print('ARM',o.name,len(o.pose.bones),o.matrix_world)
  d=o.animation_data
  if d:print('active',d.action,d.action_slot,len(d.drivers),len(d.nla_tracks))
  for b in o.pose.bones:
   if any(w in b.name.lower() for w in ('hair','arm','wrist','shoulder','palm','chest','spine','head','neck','elbow','torso','hip','finger','thumb','index','hand','thigh')):
    print('P',b.name,'parent',b.parent.name if b.parent else '-',b.rotation_mode,tuple(round(v,3) for v in o.matrix_world@b.head),[(c.type,c.influence) for c in b.constraints])
 if o.type=='MESH' and not o.hide_render:
  m=o.data;sh=m.shape_keys;ad=sh.animation_data if sh else None
  print('M',o.name,':',m.materials[0].name if len(m.materials) else '-',len(m.vertices),','.join(f.name[:12] for f in o.modifiers if f.show_render),len(o.vertex_groups),'keys',len(sh.key_blocks) if sh else 0,ad.action.name if ad and ad.action else '-',len(ad.drivers) if ad else 0)
for a in bpy.data.actions:print('AC',a.name,len(a.slots),a.frame_range[:],a.users)
for a in bpy.data.actions:
 if any(o.animation_data and o.animation_data.action==a for o in s.objects if o.type=='ARMATURE'):
  for l in a.layers:
   for st in l.strips:
    for ch in st.channelbags: print('CURVE',ch.slot_handle,Counter(f.data_path.split('"')[1] if '"' in f.data_path else f.data_path for f in ch.fcurves))
print('scene',s.name,s.frame_start,s.frame_end,s.render.fps,s.camera.name,s.camera.matrix_world)
print('tags',list(s.keys()))
