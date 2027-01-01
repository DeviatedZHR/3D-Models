from pathlib import Path
import bpy,numpy as np,json
R=Path(__file__).resolve().parents[1];U=R/'Temp'
bpy.context.scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(R/'Blender/V53.3-Shoulder-F001-170.glb'))
out={}
for k in ['S0','S1']:
 o=next(x for x in bpy.context.scene.objects if x.name.endswith(k))
 ids=np.load(U/('mcpShoulder'+k+'.npz'))['ids'];v=np.load(U/('film'+k+'.npy'),mmap_mode='r')
 print(k,o.name,len(o.data.vertices),len(o.data.shape_keys.key_blocks),flush=True)
 delta=[]
 for f in range(1,171):
  bpy.context.scene.frame_set(f);oo=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=np.empty((len(ids),3),'f');oo.data.vertices.foreach_get('co',q.ravel())
  delta.append(float(abs(q*1000-v[f,ids]).max()))
 print('max',max(delta),flush=True);assert max(delta)<.001
 out[k]=dict(max_mm=max(delta),frames=len(delta),points=len(ids))
(R/'Audit/shoulderPlayback533.json').write_text(json.dumps(out),'utf8')
