"""Compare the 156 ordered rest transforms and hierarchy on read-only V47/V48; survey stool heights."""
import sys,bpy,numpy as np,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from make48 import root,rig
rows=[];runs=[]
for tag in ('V47','V48'):
 for game in (True,False):
  role='游戏运行版' if game else '制作母版'
  path=next((root.parent/tag).glob('*'+role+'.blend'))
  bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
  scene=bpy.context.window.scene=next(t for t in bpy.data.scenes if t.name.startswith(('40','01')))
  scene.frame_set(2180);bpy.context.view_layer.update()
  bones=scene.objects['Keystone' if game else '47 · 运行姿态参考 156'].data.bones
  ref=[i['name'] for i in rig];lst=[b.name for b in bones]
  t=[(nm,bones[nm].parent.name if bones[nm].parent else '',lst.index(nm),np.asarray(bones[nm].matrix_local).tolist()) for nm in ref]
  row=dict(version=tag,role=role,rig=len(ref),indices=[m[2]for m in t],fingerprint=hashlib.sha256(json.dumps(t).encode()).hexdigest(),props=[])
  for o in scene.objects:
   if o.type=='MESH' and any(key in o.name.lower()for key in ('stool','凳','座','椅','seat','chair')):
    v=np.asarray(o.bound_box);M=np.asarray(o.matrix_world)
    x=v@M[:3,:3].T+M[:3,3]
    row['props'].append([o.name,x.min(0).tolist(),x.max(0).tolist()])
  runs.append(t);rows.append(row)
  print('RIGCHECK',role,tag,len(bones),row['fingerprint'],row['props'],flush=True)
assert runs[0]==runs[2] and runs[1]==runs[3]
(p/'binding48.json').write_text(json.dumps(rows,indent=1,ensure_ascii=False),'utf8')
