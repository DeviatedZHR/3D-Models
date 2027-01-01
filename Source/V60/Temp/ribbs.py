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
for n in ids[:3]:
 o=obj(n);v=np.array([list(x.co) for x in o.data.vertices])
 print(n, o.matrix_world,len(v),v.min(0),v.max(0),'keys',list(o.data.shape_keys.key_blocks.keys())if o.data.shape_keys else '-')
 print('vgs',[(g.name,round(sum([e.weight for i in o.data.vertices for e in i.groups if e.group==g.index]),3))for g in o.vertex_groups])
 print('at',[(i,xyz0[n][i].round(3).tolist()) for i in (0,1,2,3,4,5,10,20,60,90,120,len(v)-1)])
 print('min',[(k,int(np.sum((xyz0[n][:,2]*1000<=k)))) for k in range(1100,1321,20)])
 print(ks.pose.bones['V36-Rigid-Chest'].bone.matrix_local)
for i in [354,4350,4397,4415,4445,4471,4497,4508,4535,4575,4642,4690,4730,4750,4810,4877]:
 v,h=scan(i)
 print(i,h,flush=True)
