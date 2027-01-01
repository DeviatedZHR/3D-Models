"""Exhaustive integer-frame runtime alignment test. Compare IEEE754 coordinates, not rendered pixels."""
from pathlib import Path
import sys,bpy,hashlib,time,json,numpy as np
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from make48 import *
frames=[f for rec,start,folder in all_tracks() if rec['id']!='seat' for f in range(start,start+rec['frames'])]
result={'frames':frames,'keys':['body','shorts']+list(names),'sha256':{},'differences':{}}
for game in (True,False):
 role='游戏运行版'if game else'制作母版'
 model=next(root.glob('*'+role+'.blend'))
 t=time.perf_counter()
 bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 objs=[s.objects[n]for n in (['Game_0972','Game_0973']if game else[skin,under])]+[s.objects[k if game else v]for k,v in names.items()]
 buffers=[np.empty(len(o.data.vertices)*3,'f')for o in objs]
 print('START',role,sum(len(t)//3 for t in buffers),flush=True)
 for j,fn in enumerate(frames):
  s.frame_set(fn)
  dg=bpy.context.evaluated_depsgraph_get()
  hashes=[]
  for i,(o,a)in enumerate(zip(objs,buffers)):
   obj=o.evaluated_get(dg)
   obj.data.vertices.foreach_get('co',a)
   assert np.isfinite(a).all()
   hashes.append(hashlib.sha256(a).hexdigest())
  if game:result['sha256'][fn]=hashes
  else:
   wrong=[key for key,old,new in zip(result['keys'],result['sha256'][fn],hashes)if old!=new]
   if wrong:result['differences'][fn]=wrong
  if j%50==0:print(role,j,round(time.perf_counter()-t,2),len(result['differences']),flush=True)
 result[role]=digest(model)
(p/'extension48.json').write_text(json.dumps(result,ensure_ascii=False),'utf8')
print('BODY CLOTHS',len(frames),len(objs),len(result['differences']),flush=True)
