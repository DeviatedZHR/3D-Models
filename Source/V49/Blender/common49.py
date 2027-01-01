"""Blender-only utilities for the V48 motion split. No startup scripts are needed."""
from pathlib import Path
import bpy, hashlib, json, sys, numpy as np
here = Path(__file__).resolve().parent
root = here.parent
models = root/'Model/Blender'
rig = root/'Rig/Blender'
motion = root/'Motion/Blender'
valid = root/'Validation/Blender'
temp = root/'Temp/Blender'
source = root.parent/'V48'
roles = dict(game='游戏运行版',master='制作母版')
names = json.loads((rig/'names.json').read_bytes())
keys = ['body','shorts'] + list(names)
ctrl = 'V48 · 通用形变'
skin,under = '47 · 连续基础身体','47 · 安全裤与翻边'
def read(p):return json.loads(p.read_bytes())
def write(p,o):
 p.parent.mkdir(exist_ok=True,parents=True)
 p.write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def args():
 return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def load(p):
 bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
 bpy.context.preferences.filepaths.save_version=0
 scene=bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith(('01 · V','40 · V')))
 return scene
def targets(s,role):
 ns=['Game_0972','Game_0973',*names] if role=='game' else [skin,under,*names.values()]
 return [s.objects[n] for n in ns]
def save(p):
 p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists():raise FileExistsError(p)
 status=bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
 if 'FINISHED' not in status:raise RuntimeError((status,str(p)))
def pose_signature(scene):
 # Hash hierarchy and rest matrices independent of bone-array ordering.
 out={}
 for o in scene.objects:
  if o.type!='ARMATURE':continue
  out[o.name]=[[b.name,b.parent.name if b.parent else None,[round(a,6)for row in b.matrix_local for a in row]]for b in sorted(o.data.bones,key=lambda x:x.name)]
 return out
def meshes(scene,role):
 records={}
 for key,o in zip(keys,targets(scene,role)):
  h=hashlib.sha256()
  m=o.data
  for collection,name,size,dtype in [(m.loops,'vertex_index',1,'i'),(m.polygons,'loop_start',1,'i'),(m.vertices,'co',3,'f')]:
   ar=np.empty(len(collection)*size,dtype);collection.foreach_get(name,ar);h.update(ar)
  h.update(np.asarray(o.matrix_basis,'f').tobytes())
  h.update('\n'.join(g.name for g in o.vertex_groups).encode())
  for v in m.vertices:
   for g in v.groups:h.update(np.asarray([g.group,g.weight],'f').tobytes())
  records[key]=[o.name,len(m.vertices),len(m.polygons),h.hexdigest()]
 return records
def node_tables():
 return [o.name for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('48 / ') and 'Δ' in o.name]
def meshshots(scene,frames):
 # Directly compare all main scene mesh objects, including cloth, face and hair.
 result={}
 for f in frames:
  scene.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  record={}
  for ob in scene.objects:
   if ob.type!='MESH' or ob.hide_render or ob.name.startswith('WGT-'):continue
   o=ob.evaluated_get(dg);m=o.data
   xyz=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',xyz)
   h=hashlib.sha256(xyz);h.update(np.asarray(o.matrix_world,'f').tobytes())
   record[ob.name]=h.hexdigest()
  result[str(f)]=record
 return result
