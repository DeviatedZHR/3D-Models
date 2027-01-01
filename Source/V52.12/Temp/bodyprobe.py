import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd().parent/'V52.11/Tools'),str(Path.cwd()/'Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
o=ob['0972'];m=o.data
import bmesh
print(o.matrix_world)
print('totals',len(m.vertices), len(m.edges),len(m.polygons),len(m.loop_triangles))
print([m.name for m in m.materials])
print([(a.name,a.type)for a in o.modifiers]);print([(a.name,a.domain,a.data_type) for a in m.attributes],m.has_custom_normals)
if m.shape_keys:print([(k.name,k.value)for k in m.shape_keys.key_blocks])
print([(k.name,k.index)for k in o.vertex_groups])
bm=bmesh.new();bm.from_mesh(m)
print('n boundaries/uvseams/sharp',sum(e.is_boundary for e in bm.edges),sum(e.seam for e in bm.edges),sum(not e.smooth for e in bm.edges))
from collections import Counter
print(Counter(len(f.verts) for f in bm.faces))
print(Counter(f.material_index for f in bm.faces))
print('uv layer', [(x.name,x.active)for x in m.uv_layers])
print('edges',Counter(len(e.link_faces) for e in bm.edges))
def cc(bm):
 v=set(bm.verts)
 while v:
  c={v.pop()};fr=c.copy()
  while fr:
   fr=set(e.other_vert(p) for p in fr for e in p.link_edges)-c
   c|=fr
  v-=c
  yield c
cs=list(cc(bm));print(len(cs))
for c in sorted(cs,key=len,reverse=True)[:40]:
 v=np.array([list(x.co) for x in c])*1000
 print(len(c),np.round(v.min(0),1),np.round(v.max(0),1),Counter(len(x.link_edges)for x in c).most_common(5))

