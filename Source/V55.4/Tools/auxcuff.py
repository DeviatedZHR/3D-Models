from pathlib import Path
probe=True
exec((Path(__file__).parent/'auxloc.py').read_text('utf8'))
def check(o):
 m=evaluate(o);d=m.data;d.calc_loop_triangles()
 vv=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',vv.ravel());vv*=1000
 def stats(fi):
  tree=BVHTree.FromPolygons(vv.tolist(),fi,all_triangles=False)
  good=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(fi[a]).intersection(fi[b])]
  delta=[np.linalg.norm(vv[list(fi[a])][:,None,:]-vv[list(fi[b])][None,:,:],axis=2).min() for a,b in good]
  return [len(good),len([q for q in delta if q>.001]),round(float(max(delta,default=0)),6)]
 return stats([v.vertices[:] for v in d.polygons]),stats([v.vertices[:] for v in d.loop_triangles])
for fr in [0,37,85,120,171,*range(180,355,6)]:
 s.frame_set(fr)
 print(fr,check(obj('0942')),check(obj('0941')),flush=True)
