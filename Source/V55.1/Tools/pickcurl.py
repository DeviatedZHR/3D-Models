# One local, non-destructive test key on 0538. Base and all Fit positions remain identical.
def sculpt(strength):
 import numpy as np
 o=obj('0538')
 m=o.data
 assert len(m.vertices)==15610
 P=np.array([o.matrix_world@v.co for v in m.vertices])*1e3
 x,y,z=P.T
 ax=np.abs(x)
 def smooth(l,h,u):
  v=np.clip((u-l)/(h-l),0.,1.);return v*v*(3.-2.*v)
 # Tuck away the long jaw-side tuft. Follow the curve past the ear and lift the tips.
 outer=smooth(36,82,ax)*smooth(-78,-30,y)*smooth(108,58,y)
 bow=outer*smooth(1531,1442,z)*smooth(1383,1440,z)
 end=smooth(1475,1388,z)*smooth(16,58,ax)
 temple=smooth(1521,1451,z)*smooth(-33,-82,y)*smooth(114,66,ax)*smooth(30,52,ax)
 # Ease the hair on both sides of the face. Turn the ends in around the jaw.
 front=smooth(-40,-77,y)
 dx=np.sign(x)*(bow*2.1-end*3.15+temple*1.55)
 dy=bow*1.1+end*1.6-temple*1.8
 dz=end*(7.8-4.4*front)+bow*1.2+temple*np.where(x<0,14.6,8.0)
 # Sweep the low left strands towards the nape; retain clearance for the raised shoulder.
 tuck=smooth(-60,-121,x)*smooth(1514,1452,z)*smooth(-48,-10,y)*smooth(85,45,y)
 dx+=tuck*8.8
 dz+=tuck*6.7
 # Bring the wispy ends of the central fringe up from the eye corner.
 fringe=smooth(49,18,ax)*smooth(1568,1507,z)*smooth(-77,-99,y)
 dz+=fringe*3.15
 dx+=fringe*1.45
 D=np.column_stack((dx,dy,dz))
 # Use an almost rigid translation for the underlayer near the raised cuff.
 lower=smooth(-44,-92,x)*smooth(1474,1428,z)*smooth(-24,14,y)*smooth(85,48,y)
 D*=(1.-lower[:,None])
 support=lower[:,None]*np.array([3.0,0.,3.7])
 if True:
  # Conservative distance field around intersecting triangles; use ONE standing local rest shape only.
  from mathutils.bvhtree import BVHTree
  def rest(id):
   ev=evaluate(obj(id));ob=ev.data;ob.calc_loop_triangles()
   return np.array([ev.matrix_world@v.co for v in ob.vertices],dtype=np.float64),np.array([t.vertices[:] for t in ob.loop_triangles],dtype=int)
  def bvh(p,t):return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
  pos,t=rest('0538')
  inner=bvh(*rest('0539'))
  sel=np.linalg.norm((D+support)[t],axis=-1).max(axis=-1)>1.e-4
  tf=t[sel]
  def overlaps(A):
   b=bvh(A,tf);other={(i,-k-1)for i,k in b.overlap(inner)}
   return other.union({(i,k) for i,k in b.overlap(bvh(A,t)) if set(tf[i]).isdisjoint(t[k])})
  old=overlaps(pos)
  damp=np.ones(len(pos))
  for i in range(14):
   hit=overlaps(pos+support*.00098)-old
   if not hit:break
   affected=sorted(set().union(*(set(tf[k])| (set(t[j]) if j>=0 else set()) for k,j in hit)))
   for j in affected:
    dist=np.linalg.norm(P-P[j],axis=1)
    damp=np.minimum(damp,smooth(.75,28.,dist))
   support=lower[:,None]*np.array([3.0,0.,3.7])*damp[:,None]
   print('underlayer',i,len(hit),int(np.linalg.norm(P[affected]-[-104,26,1410],axis=1).min()),flush=True)
  damp[:]=1.
  for it in range(14):
   extra=overlaps(pos+(D*damp[:,None]+support)*.00098)-old
   if not extra:break
   ids=sorted(set().union(*(set(tf[i])| (set(t[k]) if k>=0 else set()) for i,k in extra)))
   print('preserve',it,len(extra),np.mean(P[ids],axis=0),flush=True)
   for i in ids:
    dist=np.linalg.norm(P-P[i],axis=1)
    damp=np.minimum(damp,smooth(1.35,28.,dist))
  D=D*damp[:,None]+support
  print('retained',float(np.linalg.norm(D,axis=1).max()),float(np.linalg.norm(D,axis=1).sum()),flush=True)
 key=o.shape_key_add(name='V551 · 耳侧回弯与发梢收束',from_mix=False)
 key.value=strength
 a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',a.ravel())
 key.data.foreach_set('co',np.ascontiguousarray(a+D*.001,dtype=np.float32).ravel())
 key.slider_min=0.;key.slider_max=1.
 o.data.update();update()
 print('temple key',float(np.linalg.norm(D,axis=1).max()),int(np.count_nonzero(np.linalg.norm(D,axis=1))),flush=True)
sculpt(1.)

