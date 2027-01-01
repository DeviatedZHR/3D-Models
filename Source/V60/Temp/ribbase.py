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

allh={}
for i in range(4350,4878):
 _,h=scan(i)
 if h:allh[i]=h
 if i%40==0:print('qc',i,len(allh),flush=True)
(base/'Audit/ribbase.json').write_text(json.dumps(allh),'utf8')
print('total',len(allh),sorted({k for e in allh.values()for k in e}))
