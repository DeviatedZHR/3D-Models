import bpy,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
d=np.load(D/'Temp/result.npz')
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.meshes.new('V53.4_preview')
m.from_pydata((d['p']*.001).tolist(),[],d['f'].tolist())
m.polygons.foreach_set('use_smooth',np.ones(len(d['f']),bool));m.update()
o=bpy.data.objects.new('V53.4  ·  原壳补全预览',m);bpy.context.scene.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=str(D/'Temp/X1Complete.glb'),export_format='GLB',export_materials='NONE',export_texcoords=False,export_normals=False,export_animations=False,export_skins=False)
print('ok')
