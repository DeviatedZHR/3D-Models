"""Blender standalone, no external assets or network required. Pass two project paths after --."""
import bpy,sys,json,hashlib
from pathlib import Path
params=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
base=Path(__file__).resolve().parents[1]
files=list(map(Path,params)) or [next((base/'Blender').glob('*.blend')),base/'Mapping/V536-MCP.blend']
results=[]
for i,p in enumerate(files):
 bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False)
 scenes=list(bpy.data.scenes)
 x=[str(t.filepath)for t in bpy.data.images if t.source=='FILE' and not t.packed_file and t.users]
 assert not x and not list(bpy.data.libraries),x
 report=dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),scenes={},selected=bpy.context.scene.name)
 if i==0:
  assert len(scenes)==4
  for sc in scenes:
   bpy.context.window.scene=sc
   meshes=[o for o in sc.objects if o.type=='MESH']
   arm=[o for o in sc.objects if o.type=='ARMATURE']
   assert len(arm)==1 and len(arm[0].data.bones)==156
   assert sc.frame_end==171 and sc.frame_start==0
   trial=sc['trial']
   b=next(o for o in meshes if '0972' in o.name and not o.get('surface53'))
   assert len(b.data.vertices)==12003
   report['scenes'][sc.name]=dict(bones=len(arm[0].data.bones),body=len(b.data.vertices),meshes=len(meshes),timeline=[sc.frame_start,sc.frame_end])
   for fr in (0,37,130,140,160,171):
    sc.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
    assert all(o.evaluated_get(dg).data is not None for o in meshes)
 else:
  for sc in scenes:
   if 'V53.6' not in sc.name:continue
   mesh=[x for x in sc.objects if x.type=='MESH']
   assert len(mesh)==2 and 'T1' in mesh[0].name and 'U1' in mesh[1].name
   assert mesh[0].location.x<0 and mesh[1].location.x>0
   report['scenes'][sc.name]={o.name:len(o.data.vertices)for o in mesh}
  assert len(report['scenes'])==5
 results.append(report)
 print(report,flush=True)
if not params:(base/'Audit/structure536.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf8')
