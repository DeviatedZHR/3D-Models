from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
import numpy as np
from mathutils.bvhtree import BVHTree
def p(key):
 o=evaluate(obj(key));m=o.data
 v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 a=np.array(o.matrix_world);v=v@a[:3,:3].T+a[:3,3]
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return v,t,BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def chk(f):
 s.frame_set(f);update()
 v,t,a=p('0940');b,c,g=p('0972')
 I=a.overlap(g);u=sorted(set(k for i,j in I for k in t[i]))
 if not u:u=t[2725]
 print('lap',f,len(I),u,flush=True)
 print('rest/world [mm]',[(k,*(np.round(q[k]*1000,1).tolist()for q in [r,v]))for k in u][:15],flush=True)
 print('hip',b[6080],flush=True)
o=obj('0940')
print([n.name for n in o.modifiers])
r=np.empty((len(o.data.vertices),3),'f');o.data.attributes['P1_garment'].data.foreach_get('vector',r.ravel())
for f in [690,691,693,2628,2828]:chk(f)
g=next(m.node_group for m in o.modifiers if m.name.startswith('Q1 · 步幅'))
for n in g.nodes:
 if n.label=='膝盖顶起前摆': n.inputs[0].default_value=(0,0,0)
chk(691)
