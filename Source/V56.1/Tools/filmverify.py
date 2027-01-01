"""Verify that 0953 after added cuff clearance, clothing, face and camera match the Cycles source."""
from pathlib import Path
import sys,bpy,hashlib,json,numpy as np
base=Path(__file__).resolve().parents[1]
reports={}
for file in [base/'Temp/基石少女-V56.1-T8.blend',base/'Blender/基石少女-V56.1-R1.blend']:
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 s=next(q for q in bpy.data.scenes if q.get('trial')=='B1')
 bpy.context.window.scene=s
 assert s.frame_preview_start==1900 and s.frame_preview_end==2159
 ids=['0953','0940','0938','0939','0942','0972','0010','0538','0539','0943','0962','0964']
 obs=[next(o for o in s.objects if o.name.startswith('K2 / '+i+'.') or o.name=='K2 / '+i)for i in ids]
 obs.append(next(o for o in s.objects if o.name.startswith('B1 / Dress')))
 data=[]
 for i in range(260):
  s.frame_set(1900+i)
  dg=bpy.context.evaluated_depsgraph_get()
  h=hashlib.sha256()
  for ob in obs:
   o=ob.evaluated_get(dg);v=np.empty((len(o.data.vertices),3),'f')
   o.data.vertices.foreach_get('co',v.ravel())
   h.update(v);h.update(np.array(o.matrix_world,'f').tobytes())
  h.update(np.array(s.camera.matrix_world,'f').tobytes());h.update(np.array([s.camera.data.ortho_scale],'f'))
  data.append(h.hexdigest())
  if i%60==0:print(i,flush=True)
 reports[hashlib.sha256(file.read_bytes()).hexdigest()]=data
a,b=reports.values()
v=dict(keys=ids+['Dress','Camera'],start=1900,frames=len(a),different=[1900+i for i in range(len(a))if a[i]!=b[i]],signatures=reports)
(base/'Audit/film-geometry.json').write_text(json.dumps(v,indent=1),'utf8')
print('differences',v['different'][:20],flush=True)
