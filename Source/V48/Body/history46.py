"""Read-only inventory of possible original skin and underlayers. Never saves a .blend."""
import bpy, numpy as np, hashlib, json
from pathlib import Path
D=Path(__file__).resolve().parent; root=D.parents[1]
files=[next(root.glob('*v25.blend')),next(root.glob('*v34*.blend'))]+[next((root/f'V{i}').glob('*制作母版.blend')) for i in range(42,47)]
out={}
for src in files:
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 record=dict(meshes=0,selected={},bridge_candidates=[])
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  record['meshes']+=1
  v=o.data.vertices
  if not len(v):continue
  X=np.empty((len(v),3),np.float32);v.foreach_get('co',X.ravel())
  m=np.array(o.matrix_world);Y=(X@m[:3,:3].T+m[:3,3])*1000
  lo=Y.min(0);hi=Y.max(0)
  if hi[2]>1201 and lo[2]<950 and hi[0]>25 and lo[0]<-25:
   record['bridge_candidates'].append(o.name)
  if not any(k in o.name for k in ('肩颈','脖','躯干','身体','腹','安全裤','腰腹','手掌与前臂','双腿','内衬','上身','下身','上臂','胸部','素体')):continue
  record['selected'][o.name]={'mesh_sha256':hashlib.sha256(X.tobytes()).hexdigest(),'n':len(X),'materials':[x.name if x else None for x in o.data.materials],'z_range_mm':np.around([lo[2],hi[2]],3).tolist()}
 print(src.name,len(record['selected']),len(record['bridge_candidates']),flush=True)
 out[src.name]=record
 (D/'history46.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

