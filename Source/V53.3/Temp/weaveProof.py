from pathlib import Path
import bpy,numpy as np,json
r=Path(__file__).resolve().parents[1]/'Weave';d=json.loads((r/'weave533.json').read_bytes())
for k,v in d['sets'].items():
 for t,m in v['maps'].items():
  p=bpy.data.images.load(str(r/m['file']));p.colorspace_settings.name=m['space']
  a=np.empty((p.size[1],p.size[0],4),'f');p.pixels.foreach_get(a.ravel())
  assert np.isfinite(a).all() and p.size[:]==(1024,1024)
  if t=='NormalGL':print(k,'length error',abs(np.linalg.norm(2*a[:,:,:3]-1,axis=-1)-1).max())
  print(k,t,p.depth,p.is_float,a.mean((0,1),dtype='d'))

