from pathlib import Path
import bpy,sys,json,os,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
files=Path(__file__).resolve().parent.parent/'References'
for f in files.glob('*.blend'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 with bpy.data.libraries.load(str(f),link=False) as (src,dest):
  inv={k:list(getattr(src,k)) for k in ('meshes','armatures','materials','texts','images','collections','objects')}
  dest.meshes=list(src.meshes);dest.armatures=list(src.armatures)
 print('LOAD',f.name,[(k,len(v)) for k,v in inv.items()],flush=True)
 inv['meshdata']=[]
 for m in dest.meshes:
  if m is None or not m.vertices:continue
  bb=[[round(fn(v.co[i] for v in m.vertices),5) for i in range(3)] for fn in (min,max)]
  inv['meshdata'].append(dict(name=m.name,verts=len(m.vertices),tri=len(m.loop_triangles),uv=len(m.uv_layers),keys=len(m.shape_keys.key_blocks) if m.shape_keys else 0,bounds=bb,mats=[v.name if v else None for v in m.materials]))
 inv['bones']={a.name:{b.name:list(b.head_local) for b in a.bones} for a in dest.armatures if a}
 path=Path(__file__).resolve().parent/'research'/(f.stem+'.json')
 path.write_text(json.dumps(inv,ensure_ascii=False),encoding='utf8')
 print('READ',path,flush=True)
