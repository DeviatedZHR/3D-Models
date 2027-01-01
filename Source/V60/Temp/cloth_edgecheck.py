from pathlib import Path
exec((Path('D:/model/V60/Tools')/'base.py').read_text('utf8').replace("base=Path(__file__).resolve().parents[1]","base=Path('D:/model/V60')"))
exec(tool('cloth60'));exec(tool('edging60'))
from mathutils.bvhtree import BVHTree
def points(ob):
 o=evaluate(ob);m=o.data
 W=np.array(o.matrix_world);v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 return v@W[:3,:3].T+W[:3,3]
def tris(ob):
 o=evaluate(ob);t=np.empty((len(o.data.loop_triangles),3),'i');o.data.loop_triangles.foreach_get('vertices',t.ravel())
 return t
bases=[612,635,658,681,704,729,752,775,798,821]
frames=[354,4350,4452,4465,4476,4487,4497,4500,4505,4517,4530,4546,4553,4560,4580,4738,4877]
ob={i+j:obj(f'{i+j:04d}') for i in bases for j in (0,1,2,21,22)}
tri={i:tris(ob[i]) for i in bases}
def sample():
 ans={}
 for fr in frames:
  s.frame_set(fr);update()
  rec={}
  for i in bases:
   bv=BVHTree.FromPolygons(points(ob[i]).tolist(),tri[i].tolist(),all_triangles=True)
   for j in (1,2,21,22):
    v=points(ob[i+j])
    d=np.array([bv.find_nearest(p)[3]*1000 for p in v.tolist()])
    rec[i+j]=d
  ans[fr]=rec
 return ans
before=sample()
install_cloth60();middle=sample()
install_edging60();final=sample()
report={}
for m,z in [('U1',before),('main_only',middle),('synced',final)]:
 data=np.concatenate([v for f,q in z.items() for k,v in q.items()])
 change=np.concatenate([np.abs(v-before[f][k]) for f,q in z.items() for k,v in q.items()])
 report[m]=dict(mm_median_95_max=np.percentile(data,[50,95,100]).tolist(),delta_mm_median_95_max=np.percentile(change,[50,95,100]).tolist(),legacy=max(float(np.max(np.abs(v-before[354][k]))) for k,v in z[354].items()),n=len(data))
print(report,flush=True)
(base/'Audit/clothEdges.json').write_text(json.dumps(dict(frames=frames,distances=report),indent=1),'utf8')
