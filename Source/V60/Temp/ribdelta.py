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
exec(tool('ribbon60'))
report=install_ribbon60()
s.frame_set(354);update()
ref={k:xyz(find(k)) for k in ids[:3]}
rows={}
for f in [354,3751,4321,4350,4397,4415,4445,4471,4497,4508,4535,4575,4642,4690,4730,4750,4810,4877]:
 s.frame_set(f);update()
 before={k:xyz(find(k)) for k in ids[:3]}
 for k in ids[:3]:obj(k).modifiers[0].show_viewport=False
 update()
 after={k:xyz(find(k)) for k in ids[:3]}
 rows[f]={}
 for k in ids[:3]:
  v=ref[k]
  lens=np.linalg.norm(before[k]-after[k],axis=1)*1000
  ind=v[:,2]>1.283;row=dict(root_vertices=int(ind.sum()),peak_root_mm=float(lens[ind].max()),peak_tip_mm=float(lens.max()))
  rows[f][k]=row
  obj(k).modifiers[0].show_viewport=True
 update()
 print(f,{k:[round(v['peak_root_mm'],4),round(v['peak_tip_mm'],4)]for k,v in rows[f].items()},flush=True)
(base/'Audit/ribdelta.json').write_text(json.dumps(dict(control=report,frames=rows),indent=1),'utf8')
