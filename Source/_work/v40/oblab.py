import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(next(p.parents[1].glob('*39.6*.blend'))),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1)
for o in s.objects:
 if not o.hide_render and any(a.link=='OBJECT'for a in o.material_slots):print(o.name,[(a.name,a.link)for a in o.material_slots][:3])
o=s.objects['轮廓 · 下颌描边'];print('JAW',o.visible_camera,o.is_holdout,o.visible_shadow,o.visible_diffuse,o.visible_glossy,[n.name for n in o.material_slots]);print(o.visible_transmission)

