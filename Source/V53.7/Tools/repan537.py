import bmesh,numpy as np
def repan(o,p):
 # Insert transverse controls across the long primary front panels, retaining border stitching.
 bm=bmesh.new();bm.from_mesh(o.data);nv=len(bm.verts)
 bm.verts.ensure_lookup_table()
 edges=[]; pairs=[]
 for e in bm.edges:
  i,j=[v.index for v in e.verts];a,b=p[i],p[j];x,y,z=.5*(a+b)
  if y<-119 and 36<abs(x)<110 and 1190<z<1310 and abs(a[0]-b[0])>19 and abs(a[2]-b[2])<14 and len(e.link_faces)==2:
   if all(len(f.verts)==4 for f in e.link_faces):edges.append(e);pairs.append((i,j))
 print('new front',len(edges),pairs[:6],flush=True)
 if not edges:return 0
 bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
 bm.verts.index_update();bm.verts.ensure_lookup_table()
 L=[k.name for k in o.data.shape_keys.key_blocks]
 layer=bm.verts.layers.shape.get(L[0])
 pp=np.array([v[layer][:] for v in bm.verts])
 assert np.max(abs(pp[:nv]-np.array([v.co[:]for v in o.data.shape_keys.key_blocks[0].data])))<1e-5
 bins=[]
 for v in bm.verts:
  if v.index<nv:continue
  a,b=min(pairs,key=lambda ab:np.linalg.norm(.5*(pp[ab[0]]+pp[ab[1]])-pp[v.index]))
  bins.append([v.index,a,b])
  for tag in L:
   key=bm.verts.layers.shape.get(tag)
   v[key]=(bm.verts[a][key]+bm.verts[b][key])*.5
  v.co=(bm.verts[a].co+bm.verts[b].co)*.5
 bm.to_mesh(o.data);bm.free();o.data.update()
 # Controlled crown on the crosswise midpoints. No change on the bound opening edge.
 q=o.shape_key_add(name='V53.7 · 横弧控制行',from_mix=False);q.value=1
 vg=o.vertex_groups.new(name='V53.7 · 新增横弧控制点')
 for i,a,b in bins:
  q.data[i].co.y-=.0009
  vg.add([i],1,'REPLACE')
 from base536 import track
 track(o)
 return len(bins)

