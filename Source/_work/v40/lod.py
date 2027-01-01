import bpy,sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'fit.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);rig=s.objects['Keystone']
results={}
for o in s.objects:
 if not o.name.startswith('Game_'):continue
 key=int(o.name[5:]);sz=len(o.data.loop_triangles)
 if o.data.shape_keys:o.shape_key_clear()
 if sz<40:continue
 o.modifiers.clear()
 mod=o.modifiers.new('Distance','DECIMATE');mod.decimate_type='COLLAPSE'
 mod.ratio=.72 if key in (10,422,423,12) else .49 if 934<=key<=966 or key==538 else .41
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.modifier_apply(modifier=mod.name)
 for v in o.data.vertices:
  weights=sorted([(w.weight,w.group)for w in v.groups],reverse=True)
  for w,i in weights[4:]:o.vertex_groups[i].remove([v.index])
  t=sum(w for w,i in weights[:4])
  if t:
   for w,i in weights[:4]:o.vertex_groups[i].add([v.index],w/t,'REPLACE')
 mod=o.modifiers.new('Skin','ARMATURE');mod.object=rig
 results[key]=[sz,len(o.data.loop_triangles)]
print('lod1',sum(len(o.data.loop_triangles)for o in s.objects if o.name.startswith('Game_')))
(p/'lod.json').write_text(json.dumps(results))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'lod.blend'),compress=True,relative_remap=False)

