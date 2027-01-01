from pathlib import Path
import bpy,json
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Blender'/'基石少女-V55-H2.blend'),load_ui=True,use_scripts=False)
s=bpy.context.scene
print('Start',s.name,s.get('trial'),s.frame_current,s.render.engine,s.view_settings.view_transform,flush=True)
assert s.get('trial')=='B1'
o=next(o for o in s.objects if o.get('id524')=='0538')
print('locks',o.data.shape_keys.key_blocks[-1].name,o.data.shape_keys.key_blocks[-1].value)
assert o.data.shape_keys.key_blocks[-1].value==1
print('new drivers',[(g.name,len(g.animation_data.drivers)) for g in bpy.data.node_groups if g.name.startswith('55 · ') and g.animation_data])
print('start defaults',[(a.spaces.active.shading.type,a.spaces.active.region_3d.view_distance) for a in bpy.context.screen.areas if a.type=='VIEW_3D'])
