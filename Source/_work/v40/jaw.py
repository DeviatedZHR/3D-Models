import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
for nm in ['fit','lod','transfer']:
 bpy.ops.wm.open_mainfile(filepath=str(p/(nm+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.scene;o=s.objects['Game_0012']
 with bpy.data.libraries.load(str(next(p.parents[1].glob('*39.6*.blend'))),link=False)as(a,b):b.materials=['34 · 轮廓 · 颏缘']
 mat=b.materials[0]
 print('nodes',[(z.type,z.name)for z in mat.node_tree.nodes],flush=True)
 print('USED',set(f.material_index for f in o.data.polygons))
 o.data.materials.clear();o.data.materials.append(mat)
 o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
 bpy.data.orphans_purge(do_recursive=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/(nm+'R.blend')),compress=True,relative_remap=False)

