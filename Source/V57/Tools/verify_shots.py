"""Compare evaluated geometry, including all dependencies affected by the hand pressure field."""
from pathlib import Path
import sys,bpy,hashlib,json,numpy as np
base=Path(__file__).resolve().parents[1]
version=sys.argv[-1]
file=base/('Temp/first' if version=='initial' else 'Blender')/'基石少女-V57-S1.blend'
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1')
bpy.context.window.scene=s
assert s.frame_preview_start==2460 and s.frame_preview_end==2851 and s.frame_end==3739
ids=['0953','0940','0938','0939','0941','0942','0972','0010','0538','0539','0943','0962','0964']
obs=[next(o for o in s.objects if o.name.startswith('K2 / '+i+'.') or o.name=='K2 / '+i)for i in ids]
obs += [o for o in s.objects if o.type=='MESH' and o not in obs and any(m.name.startswith('Q1 · 步幅') for m in o.modifiers)]
data={}
for i in [37,130,403]+list(range(2460,2852)):
 s.frame_set(i)
 dg=bpy.context.evaluated_depsgraph_get()
 h=hashlib.sha256()
 for ob in obs:
  o=ob.evaluated_get(dg);v=np.empty((len(o.data.vertices),3),'f')
  o.data.vertices.foreach_get('co',v.ravel())
  h.update(v);h.update(np.array(o.matrix_world,'f').tobytes())
 h.update(np.array(s.camera.matrix_world,'f').tobytes());h.update(np.array([s.camera.data.ortho_scale],'f'))
 data[str(i)]=h.hexdigest()
 if i%60==0:print(i,flush=True)
report=dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),objects=[o.name for o in obs],samples=data)
(base/'Audit'/('shots-'+version+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
