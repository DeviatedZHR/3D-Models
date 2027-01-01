# One local, non-destructive test key on 0538. Base and all Fit positions remain identical.
def testlock(strength):
 import numpy as np
 o=obj('0538')
 m=o.data
 assert len(m.vertices)==15610
 P=np.array([o.matrix_world@v.co for v in m.vertices])*1e3
 x,y,z=P.T
 ax=np.abs(x)
 def smooth(l,h,u):
  v=np.clip((u-l)/(h-l),0.,1.);return v*v*(3.-2.*v)
 # Temporal hair escapes the outer canthus. Ease into the cheek curl. Preserve the mounting of the two star pins.
 front=smooth(-55,-81,y)
 k=smooth(39,65,ax)*smooth(104,71,ax)*smooth(1465,1503,z)*smooth(1566,1514,z)*front
 k*=np.where(x>0,smooth(1536,1508,z)*.42,1.)
 # Small parting in the central bang.
 mid=smooth(45,12,ax)*smooth(1572,1516,z)*smooth(-80,-99,y)
 dx=np.sign(x)*k*6.6+mid*4.4
 dy=k*1.3
 dz=mid*1.3+k*2.2
 D=np.column_stack((dx,dy,dz))
 if tag=='H2':
  # Conservative distance field around intersecting triangles; use ONE standing local rest shape only.
  from mathutils.bvhtree import BVHTree
  def rest(id):
   ev=evaluate(obj(id));ob=ev.data;ob.calc_loop_triangles()
   return np.array([ev.matrix_world@v.co for v in ob.vertices],dtype=np.float64),np.array([t.vertices[:] for t in ob.loop_triangles],dtype=int)
  def bvh(p,t):return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
  pos,t=rest('0538')
  inner=bvh(*rest('0539'))
  sel=np.linalg.norm(D[t],axis=-1).max(axis=-1)>1.e-4
  tf=t[sel]
  def overlaps(A):
   b=bvh(A,tf);other={(i,-k-1)for i,k in b.overlap(inner)}
   return other.union({(i,k) for i,k in b.overlap(bvh(A,t)) if set(tf[i]).isdisjoint(t[k])})
  old=overlaps(pos)
  damp=np.ones(len(pos))
  for it in range(14):
   extra=overlaps(pos+D*(.00098*damp[:,None]))-old
   if not extra:break
   ids=sorted(set().union(*(set(tf[i])| (set(t[k]) if k>=0 else set()) for i,k in extra)))
   print('preserve',it,len(extra),np.mean(P[ids],axis=0),flush=True)
   for i in ids:
    dist=np.linalg.norm(P-P[i],axis=1)
    damp=np.minimum(damp,smooth(1.35,21.,dist))
  D*=damp[:,None]
  print('retained',float(np.linalg.norm(D,axis=1).max()),float(np.linalg.norm(D,axis=1).sum()),flush=True)
 key=o.shape_key_add(name='V55 · 鬓角让眼与刘海偏分',from_mix=False)
 key.value=strength
 a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',a.ravel())
 key.data.foreach_set('co',np.ascontiguousarray(a+D*.001,dtype=np.float32).ravel())
 key.slider_min=0.;key.slider_max=1.
 o.data.update();update()
 print('temple key',float(np.linalg.norm(D,axis=1).max()),int(np.count_nonzero(np.linalg.norm(D,axis=1))),flush=True)
testlock(1.)
