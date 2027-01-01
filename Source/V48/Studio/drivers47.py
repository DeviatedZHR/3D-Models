"""Resolve appended references to the authoring scene's own V44 controller before save."""
import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from make47 import *
def fix(s):
 active=s.objects['V44 · 接触修正']
 print('active',active.name,active.items() and dict(active.items()),flush=True)
 changed=[]
 def repair(dat,k):
  if not dat or not dat.animation_data:return
  for d in dat.animation_data.drivers:
   for v in d.driver.variables:
    for t in v.targets:
     if t.id==None or t.id.name.startswith('V44 · 接触修正'):
      print('remap',k,t.id,t.data_path,flush=True)
      active.path_resolve(t.data_path)
      t.id=active;changed.append([k,t.data_path])
 for k in names:
  src=bpy.data.objects['47 · 运行索引 · '+k]
  for a in [src,src.data,src.data.shape_keys]:repair(a,k)
  for m in src.modifiers:
   if m.type=='NODES':repair(m.node_group,k)
  if k=='Game_0947':print('chest',src.data.shape_keys and len(src.data.shape_keys.key_blocks),src.data.shape_keys and src.data.shape_keys.animation_data,src.data.shape_keys and src.data.shape_keys.animation_data and src.data.shape_keys.animation_data.action,flush=True)
 return changed
if __name__=='__main__':
 dest=next(root.glob('*V47-制作母版.blend'))
 data=json.loads((p/'built47_master.json').read_bytes())
 assert digest(dest)==data['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
 data['remap']=fix(s)
 s.frame_set(2180);bpy.context.view_layer.update()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 data['sha256']=digest(dest);data['bytes']=dest.stat().st_size
 (p/'built47_master.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
 print('corrected',data['bytes'],flush=True)
