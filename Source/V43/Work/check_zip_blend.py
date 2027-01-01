import bpy
from pathlib import Path
p=Path(__file__).resolve().parent/'Scratch/FinalZip/V43'
for f in p.glob('*.blend'):
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 miss=[(x.name,x.filepath)for x in bpy.data.images if x.source=='FILE' and not x.packed_file and x.filepath and not Path(bpy.path.abspath(x.filepath)).is_file()]
 print('ARCHIVE_BLENDER',f.name,len(bpy.data.objects),len(bpy.data.armatures),'missing',len(miss),str(miss)[:280],flush=True)
 print('LIBRARIES',[(x.name,Path(bpy.path.abspath(x.filepath)).exists())for x in bpy.data.libraries])
 s=bpy.context.scene
 for i in [1,719,750,844,1192]:
  s.frame_set(i);g=bpy.context.evaluated_depsgraph_get()
  print('FRAME-EVAL',i,len(g.objects),flush=True)
