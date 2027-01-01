exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'probe2.py'),encoding='utf-8-sig').read().split("if (v/")[0])
s.frame_set(1)
shirt=s.objects['31 · 立领与挂颈胸片']
X,Y,t=geo(shirt)
print('shirt',len(X),len(shirt.data.vertices),shirt.data.shape_keys,[(m.type,m.show_viewport) for m in shirt.modifiers],[g.name for g in shirt.vertex_groups])
def model(s,shirt,neck):
 def local():
  bpy.context.view_layer.update()
  e=shirt.evaluated_get(bpy.context.evaluated_depsgraph_get())
  return np.array([a.co[:] for a in e.data.vertices])*1000.
 Q=local()
 rows=[neck(q) for q in X]
 shirt.vertex_groups.clear()
 wg={k:shirt.vertex_groups.new(name=k) for k in sorted(set(k for row in rows for k in row))}
 for i,row in enumerate(rows):
  for k,w in row.items():wg[k].add([i],w,'REPLACE')
 src=[(kb,np.array([p.co[:] for p in kb.data]))for kb in shirt.data.shape_keys.key_blocks] if shirt.data.shape_keys else []
 orig=np.array([a.co[:]for a in shirt.data.vertices])
 def offset(d):
  for kb,co in src:
   kb.data.foreach_set('co',np.ascontiguousarray(co+d*.001,'f').ravel())
  shirt.data.vertices.foreach_set('co',np.ascontiguousarray(orig+d*.001,'f').ravel())
  if src:shirt.data.shape_keys.update_tag()
  shirt.data.update()
 V=local();J=[]
 for axis in np.eye(3):
  offset(axis);J.append(local()-V)
 inv=np.linalg.inv(np.stack(J,axis=-1));ds=np.zeros_like(Q)
 for k in range(3):
  ds+=np.einsum('ijk,ik->ij',inv,Q-V)
  offset(ds);V=local()
 print('err',np.linalg.norm(Q-V,axis=1).max())

neck=runpy.run_path(str(v/'corner.py'))['neck']
frames=[85,191,55,78,123]
Ts={}
for fr in frames:
 s.frame_set(fr)
 P,F,T=geo(skin);Ts[fr]=T
for dx,dy in [(i,j)for i in (3,6,9,12,15) for j in (8,15,25)]:
 s.frame_set(1)
 model(s,shirt,lambda q:neck(q+[np.sign(q[0])*dx,dy,0]))
 count=[]
 for fr in frames:
  s.frame_set(fr)
  ex=shirt.evaluated_get(bpy.context.evaluated_depsgraph_get())
  pp=[ex.matrix_world@q.co*1000 for q in ex.data.vertices]
  tt=BVHTree.FromPolygons(pp,Y.tolist(),all_triangles=True)
  count.append(len(tt.overlap(Ts[fr])))
 print('result',dx,dy,count,flush=True)

