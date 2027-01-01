from pathlib import Path
__file__=str(Path('V60/Tools/ribbon60.py').resolve())
exec((Path(__file__).parent/'base.py').read_text('utf8'))
from mathutils.bvhtree import BVHTree
ids=['0948','0949','0950','0940','0937','0952','0953','Dress','Trim','0972','Metal','0941','0942','0938','0939']
def find(i):return obj(i) if i not in ['Dress','Trim'] else next(o for o in s.objects if o.name.startswith('B1 / Dress' if i=='Dress' else 'S1 / '))
def xyz(o):
 d=evaluate(o);m=d.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);M=np.asarray(d.matrix_world)
 return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def tr(o):
 m=evaluate(o).data;t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);return t.reshape(-1,3)
ts={k:tr(find(k))for k in ids}
def scan(i):
 s.frame_set(i);update()
 v={k:xyz(find(k))for k in ids};bb={k:(r.min(0),r.max(0))for k,r in v.items()}
 trees={}
 def tree(k):
  if k not in trees:trees[k]=BVHTree.FromPolygons(v[k].tolist(),ts[k].tolist(),all_triangles=True)
  return trees[k]
 hits={}
 for n,k in enumerate(ids[:3]):
  for j in ids[n+1:]:
   if (bb[k][1]<bb[j][0]).any()or(bb[k][0]>bb[j][1]).any():continue
   a=tree(k).overlap(tree(j))
   if a:
    idx=ts[k][np.array(a)[:,0]]
    verts=xyz0[k][idx].reshape(-1,3)*1000
    hits[k+'/'+j]=[len(a),int(verts[:,2].min()),int(verts[:,2].max())]
 return v,hits
xyz0={k:xyz(find(k)) for k in ids}
for b in ks.pose.bones:
 if any(j in b.name for j in ['Silk','Scarf','Ribbon','Rigid-Chest']):
  print(b.name,b.parent.name if b.parent else None, 'pose',b.rotation_mode,tuple(round(j,5)for j in b.rotation_quaternion), 'rest',list(b.bone.head_local),list(b.bone.tail_local),'constraints', [x.name for x in b.constraints])
for i in [354,4350,4585]:
 s.frame_set(i);update()
 print(i,[tuple(round(j,4)for j in ks.pose.bones[b].rotation_quaternion) for b in ['V36-Scarf.R','Silk_949_1','Silk_949_2']])
for n in ids[:3]:
 o=obj(n);print('Mods',n,[m.type for m in o.modifiers])
print('at354')
s.frame_set(354);update()
for i in range(0,22,2):
 v=xyz0['0949'].copy();w=xyz0['0953']
 v[:,1]-=i*.001*(np.clip((1.274-v[:,2])/.114,0,1)**1.25)
 tr1=BVHTree.FromPolygons(v.tolist(),ts['0949'].tolist(),all_triangles=True)
 tr2=BVHTree.FromPolygons(w.tolist(),ts['0953'].tolist(),all_triangles=True)
 print(i,len(tr1.overlap(tr2)))
