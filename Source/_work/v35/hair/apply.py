import json,bpy,numpy as np
from pathlib import Path
def apply(s):
 v=Path(__file__).resolve().parent
 d=np.load(v/'delta.npz')
 o=next(o for o in s.objects if o.name.startswith('银发 · 11 主体'))
 m=o.data
 assert m.users==1 and len(o.users_scene)==1 and not o.hide_render and len(m.vertices)==18656
 orig=m.shape_keys.key_blocks[0]
 k=o.shape_key_add(name='35 · 侧发弧面与颊侧收尖',from_mix=False)
 x=np.empty((len(m.vertices),3),'f');orig.data.foreach_get('co',x.ravel())
 D=d['D']
 k.data.foreach_set('co',np.ascontiguousarray(x+D,dtype='f').ravel())
 k.relative_key=orig;k.value=1.;k.slider_min=0;k.slider_max=1
 m.shape_keys.update_tag()
 for suffix,a in [('Depth','mask'),('Tangent','tan')]:
  att=m.attributes['V32.'+suffix];att.data.foreach_set('vector',np.ascontiguousarray(d[a],dtype='f').ravel())
 m.update()
 o['V35']='保留 V32 发束拓扑，以形态键分区调节侧发与耳后曲面。V32.Depth 和 V32.Tangent 只在受影响区域更新。'
 shift=np.linalg.norm(D*1000.,axis=1)
 return dict(mesh=o.name,shape=k.name,control_points=int(len(m.vertices)),changed_005mm=int((shift>.05).sum()),max_mm=float(shift.max()),source=str(d['source_hash']),branches=int(len(np.unique(d['labels']))-1))
