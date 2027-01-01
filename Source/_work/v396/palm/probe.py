from pathlib import Path
root=Path(__file__).resolve().parent
exec((root.parents[1]/'v395'/'common.py').read_text())
s=load(root.parents[1]/'v395'/'approved.blend');r=s.objects['RIG_FEMEND'];B=r.pose.bones
hands=[sel('手掌与前臂.'+ss)for ss in 'LR'];legs=[sel('双腿 ·'),sel('35 · 安全')];O=hands+legs
at(1000)
for o in O:
 print(o.name,len(o.data.vertices),len(P(o)),[(m.name,m.type,m.show_viewport)for m in o.modifiers],flush=True)
print([(k,b.parent and b.parent.name,b.rotation_mode)for k,b in B.items() if k.endswith('.R') and any(q in k.lower()for q in ['wrist','index','middle','ring','little','pink','thumb','finger','palm','hand'])],flush=True)
cs={(c.data_path,c.array_index):c for l in r.animation_data.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves}
print([(k[0],len(c.keyframe_points))for k,c in cs.items() if k[1]==0 and any(q in k[0].lower()for q in ['wrist','index','middle','ring','little','pink','thumb','finger','palm','hand'])],flush=True)
F=[tris(o).tolist()for o in O]
T=[1079,1085,915,920,1000,1065,844,1100]
for f in T+[a for a in range(701,1277)if a not in T]:
 s.frame_set(f);X=[P(o)for o in O];trees={}
 def tree(i):
  if i not in trees: trees[i]=BVHTree.FromPolygons(X[i].tolist(),F[i],all_triangles=True)
  return trees[i]
 n=[len(tree(i).overlap(tree(j))) if (X[i].min(0)<=X[j].max(0)).all() and (X[j].min(0)<=X[i].max(0)).all() else 0 for i,j in [(0,2),(0,3),(1,2),(1,3),(0,1)]]
 if f in T or sum(n)>0:
  print(f,n,*[tuple(np.round(np.array(B[k].head)*1e3).astype(int).tolist()) for k in ['IK-Wrist.L','IK-Wrist.R','Thigh.L','Thigh.R']],flush=True)
 if f in T:
  np.savez(root/f'test{f}.npz',**{str(i):xx for i,xx in enumerate(X)},**{k:np.array(b.matrix)for k,b in B.items()})
print('finished')
