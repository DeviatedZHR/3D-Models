import bpy as b
from pathlib import Path
here=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(here.parents[1]/'V49'/'Model'/'Blender'/'game.blend'))
s=b.context.scene
print('render',s.render.engine,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.film_transparent,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure)
print('camera',s.camera.name if s.camera else '-',s.camera.matrix_world if s.camera else '-',s.camera.data.type if s.camera else '-',s.camera.data.ortho_scale if s.camera else '-')
for o in b.data.objects:
 if o.type in ('LIGHT','CAMERA'):print(o.name,o.location)
print('obj',b.data.objects['Game_0938'].matrix_world,b.data.objects['Game_0938'].bound_box[0][:])
