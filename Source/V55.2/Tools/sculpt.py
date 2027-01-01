"""F1 -> R1. A single relative key in rest coordinates, no frame-by-frame offsets."""
import numpy as np
from mathutils.bvhtree import BVHTree
def sculpt552():
 def geo(o):
  ev=evaluate(o);m=ev.data;m.calc_loop_triangles()
  return np.array([ev.matrix_world@v.co for v in m.vertices]),np.array([f.vertices[:] for f in m.loop_triangles],dtype=int)
 def bvh(p,t):return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
 def smooth(l,h,u):
  v=np.clip((u-l)/(h-l),0.,1.);return v*v*(3.-2.*v)
 o=obj('0538');m=o.data;pos,t=geo(o);P=pos*1000.;x,y,z=P.T;ax=abs(x)
 # A single volume field curls the three major lower masses together.
 # Avoid a heavy outline at the neck by lifting the underlayer behind the ear.
 S=smooth
 side=S(33,79,ax)*S(-53,-5,y)*S(107,51,y)
 nape=S(30,82,y)*S(1572,1473,z)
 belly=S(1557,1480,z)*S(1416,1472,z)
 turn=S(1482,1414,z)
 outer=S(82,117,ax)
 under=S(92,54,ax)*S(25,47,ax)*S(-32,11,y)*S(121,52,y)*S(1490,1420,z)
 # Off-centre part – straighter near the temple and softer S profile under the two stars.
 flick=S(99,137,ax)*S(-26,7,y)*S(69,26,y)*S(1570,1512,z)*S(1440,1498,z)
 curl=S(1565,1466,z)*S(-30,27,y)*S(145,100,y)*S(44,104,ax)
 ear=S(1532,1455,z)*S(1390,1431,z)*S(115,80,ax)*S(42,63,ax)*S(-59,-12,y)*S(70,28,y)
 dx=side*(3.5*belly-6.3*turn)+under*10.8+flick*np.where(x>0,7.8,4.7)+ear*1.75
 dy=side*(2.7*belly-9.4*turn)+under*3.8+flick*1.5+ear*1.9
 dz=side*(3.7*belly+6.2*turn)+under*11.3+flick*np.where(x>0,-3.6,1.5)+ear*1.3
 # Group the bottom edge of the nape into broad arcs, leaving the middle slightly longer.
 dx=dx+nape*S(10,50,ax)*(-3.5*turn+2.8*belly)
 dy=dy+nape*(2.8*belly-8.5*turn)
 dz=dz+nape*turn*(2.8-4.5*np.cos((ax+6)*.097))
 # Keep the brim of the raised sleeve clear as the tips turn inward.
 keep=S(-58,-92,x)*S(1493,1452,z)*S(-29,5,y)*S(86,52,y)
 D=np.column_stack((np.sign(x)*dx,dy,dz))*(1.-keep[:,None])
 # Keep unaffected edge contacts at the five existing ear locks and within dense clumps.
 a=bvh(*geo(obj('0539')));b=bvh(*geo(obj('F1.SideLocks')))
 sel=np.linalg.norm(D[t],axis=-1).max(axis=-1)>1.e-5
 tf=t[sel]
 def overlaps(p):
  tr=bvh(p,tf)
  return {(i,-1-k) for i,k in tr.overlap(a)} | {(i,-100000-k) for i,k in tr.overlap(b)} | {(i,k) for i,k in tr.overlap(bvh(p,t)) if set(tf[i]).isdisjoint(t[k])}
 old=overlaps(pos)
 damp=np.ones(len(pos))
 def limit(ids,rad=19.):
  for j in ids:
   dist=np.linalg.norm(P-P[j],axis=1)
   np.minimum(damp,S(1.8,rad,dist),out=damp)
 def norm(P):
  v=P[tf];return np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 def lens(P):return np.linalg.norm(P[tf]-P[tf[:,[1,2,0]]],axis=-1)
 l0=lens(pos)
 n0=norm(pos);V=np.linalg.norm(n0,axis=-1)
 for it in range(26):
  q=pos+D*damp[:,None]*.00098
  extra=overlaps(q)-old
  n1=norm(q);L=lens(q)
  bad=((n0*n1).sum(axis=-1)<V*np.linalg.norm(n1,axis=-1)*.42)|(((L<.585*l0)|(L>1.55*l0))&(l0>.000095)).any(axis=1)
  if not extra and not bad.any():break
  ends=np.unique(tf[bad].ravel())
  ids=sorted(set(ends).union(*(set(tf[i])| (set(t[k]) if k>=0 else set()) for i,k in extra)))
  print('safeguard',it,len(extra),len(ids),np.mean(P[ids],axis=0),flush=True)
  limit(ids,26.)
 D=D*damp[:,None]
 key=o.shape_key_add(name='V552 · 侧后聚束',from_mix=False)
 a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',a.ravel())
 key.data.foreach_set('co',np.ascontiguousarray(a+D*.001,dtype=np.float32).ravel())
 key.value=1.;key.slider_min=0.;key.slider_max=1.
 m.update();update()
 print('Moved',np.count_nonzero(np.linalg.norm(D,axis=1)>1e-4),np.round(np.max(np.abs(D),axis=0),3),np.round(np.linalg.norm(D,axis=1).sum()),flush=True)
sculpt552()

# Sweep meshes
exec((base/'Tools/sweeps.py').read_text('utf8'))
