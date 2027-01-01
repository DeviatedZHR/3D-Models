import bpy,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent
src=next((p/'Frames').glob('*游戏运行版.blend'))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
print('game scenes',s.name,s.world.name,[(o.name,o.type)for o in s.objects if o.type not in ['MESH','ARMATURE']])
for o in s.objects:
 if o.type=='LIGHT':print(o.data.type,o.data.energy,o.data.color[:],o.matrix_world)
