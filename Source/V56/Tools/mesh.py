from mathutils.bvhtree import BVHTree
def get(k):
 if k in ('Dress','Trim','driver'):
  return next(o for o in s.objects if o.name.startswith(dict(Dress='B1 / Dress',Trim='S1 / 白裙折边',driver='B1 · 白裙下摆驱动源')[k]))
 return obj(k)
def surface(k):
 ob=evaluate(get(k));m=ob.data;v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return v.astype(float),t
def bvh(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def nearest(v,tr):return np.array([tr.find_nearest(tuple(p))[3] for p in v])
def sample(f):
 s.frame_set(f);update()
def coords(v):return np.round(np.array(v)*1000,1).tolist()
