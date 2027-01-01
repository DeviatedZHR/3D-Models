from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
from mathutils.bvhtree import BVHTree
import numpy as np
cc=(base/'Tools/contacts55.py').read_text('utf8')
exec('def geom(o):'+cc.split('def geom(o):')[1].split('def test(')[0])
exec((base/'Tools/pickcurl.py').read_text('utf8').split(' support=')[0]+' return P,D,lower,smooth')
P,D,lower,smooth=sculpt(1.)
o=obj('0538')
pos,t=geom(o);inner=bvh(*geom(obj('0539')))
s.frame_set(37);update()
arm=geom(o)[0]
contacts={k:bvh(*geom(obj(k))) for k in ('0974','0954')}
def report(x):
 return {k:bvh(x,t).overlap(bt)for k,bt in contacts.items()}
init=report(arm)
for k,v in init.items():
 ids=np.unique(t[[p[0] for p in v]])
 print(k,'init',len(v),ids,np.round(P[ids],2),flush=True)
sel=np.linalg.norm((D+lower[:,None]*np.array([5.35,0.,3.5]))[t],axis=-1).max(axis=-1)>1.e-4
ts=t[sel]
def bvh0(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def overlaps(A):
 b=bvh0(A,ts);oth={(i,-k-1)for i,k in b.overlap(inner)}
 q=np.array(b.overlap(bvh0(A,t)),dtype=int)
 match=(ts[q[:,0],:,None]==t[q[:,1],None,:]).any(axis=(1,2))
 return oth.union(map(tuple,q[~match]))
old=overlaps(pos)
def params(x,y,z,r,l=.75,itmax=7):
 supp=lower[:,None]*np.array([x,y,z]);damp=np.ones(len(pos))
 for i in range(itmax):
  hit=overlaps(pos+supp*.00098)-old
  if not hit:break
  affected=sorted(set().union(*(set(ts[k])| (set(t[j]) if j>=0 else set()) for k,j in hit)))
  for j in affected:
   damp=np.minimum(damp,smooth(l,r,np.linalg.norm(P-P[j],axis=1)))
  supp=lower[:,None]*np.array([x,y,z])*damp[:,None]
 stats=report(arm+(D+supp)*.00098)
 print('candidate',x,y,z,r,l,'self',len(hit),'iter',i,'contacts',[len(q)for q in stats.values()],flush=True)
 if sum(len(q)for q in stats.values())==0 and not hit:
  print('PASS support',x,y,z,r,l,flush=True)
  damp[:]=1.
  for it in range(14):
   extra=overlaps(pos+(D*damp[:,None]+supp)*.00098)-old
   if not extra:break
   ids=sorted(set().union(*(set(ts[i])| (set(t[k]) if k>=0 else set()) for i,k in extra)))
   for j in ids:
    damp=np.minimum(damp,smooth(1.35,28.,np.linalg.norm(P-P[j],axis=1)))
  allstats=report(arm+(D*damp[:,None]+supp)*.00098)
  if not extra and not any(allstats.values()):
   print('PASS FULL',x,y,z,r,l,flush=True)
   return True
 return False
ok=0
for q in [(x,0.,z,r) for x,z in [(5.9,3.7),(4.,4.),(1.,3.9),(3.,3.7),(-2.,3.9),(0.,3.7)] for r in (28,26,22,17,14,31)]+[(5.9,0,3.7,21),(5.35,0,3.5,18.5),(5.2,0,3.5,22),(5.2,0,4.1,22),(5.35,0,4.7,20),(5,0,4,18),(3.2,0,5.5,18),(0.,0.,3.8,21),(2.,0.,3.8,21),(1,0,5.1,21),(3.,1.,5.1,21),(4.,0,5.9,20),(2.9,0,6.0,18),(1.,1.1,3.9,24),(0.,-1,3.9,20),(3,0,4.8,24),(3,0,5.1,22),(5.9,0,3.7,21),(5.65,0,3.7,21),(5.7,0,3.5,20),(6,0,4.2,23),(5.9,0,3.7,19),(6,0,4,24),(5.,0,4,24),(5,0,4.5,21),(4.7,0,4.7,23),(5.5,-1,3.7,22),(6.1,.5,3.8,22),(7,0,5,24)]:
 ok+=params(*q)
 if ok>=2:break



