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
model(s,shirt,runpy.run_path(str(v/'corner2.py'))['neck'])
import json
links=json.load(open(v.parent/'seams.json',encoding='utf8'))
js=s.objects['35 · 肩缝 · 肩袖与开襟内侧衔接']
shirtP=X.copy();X,Y,t=geo(js)
C=runpy.run_path(str(v/'corner2.py'));step=C['step']
def remap():
 for i,n,j,d in links:
  if '立领' not in n:yield {js.vertex_groups[g.group].name:g.weight for g in js.data.vertices[i].groups};continue
  W=C['neck'](shirtP[j]);a=step(.25,6,d);W2=C['A']['shoulder'](X[i],'L' if X[i][0]>0 else 'R');yield C['A']['unit']({k:W.get(k,0)*(1.-a)+W2.get(k,0.)*a for k in set(W)|set(W2)})
G=list(remap());it=iter(G);model(s,js,lambda p:next(it))
for fr in [1,85,191,25,55,78,95,109,123,137,161,180,200,215]:
 s.frame_set(fr)
 P,F,T=geo(skin)
 if fr==1:Q=P
 for o in s.objects:
  if o.type!='MESH' or o.hide_render or not o.name.startswith(('31 · 肩部','31 · 钴蓝','31 · 立领','35 · 肩缝')):continue
  X,Y,t=geo(o); pairs=T.overlap(t)
  if pairs:
   idx=np.unique(F[np.array(pairs)[:,0]])
   print(fr,o.name,len(pairs),P[idx].min(0).round(1),P[idx].max(0).round(1),Q[idx].min(0).round(1),Q[idx].max(0).round(1),flush=True)



