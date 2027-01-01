import bpy,sys,zipfile
from pathlib import Path
base=Path(__file__).resolve().parent.parent
dst=base/'Work/IndependentQA'
with zipfile.ZipFile(next(base.glob('*独立归档.zip'))) as z:
 for name in z.namelist():
  if not name.endswith('.blend'):continue
  assert Path(name).name==name and not (dst/name).exists()
  blend=z.extract(name,dst)
  bpy.ops.wm.open_mainfile(filepath=blend,use_scripts=False,load_ui=False)
  scene=next(s for s in bpy.data.scenes if s.name.startswith(('01','40')))
  bpy.context.window.scene=scene
  scene.frame_set(1058)
  g=bpy.context.evaluated_depsgraph_get()
  print('COLD:',name,len(scene.objects),sum(len(o.evaluated_get(g).data.vertices) for o in scene.objects if o.type=='MESH' and not o.hide_render),len(bpy.data.libraries))
  print('External:',[i.name for i in bpy.data.images if i.source in ('FILE','TILED','MOVIE','SEQUENCE')and not i.packed_file and i.users>0][:9])
  print('Paths:',list(bpy.utils.blend_paths(absolute=True,packed=False))[:2])
