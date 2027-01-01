import sys
sys.path.insert(0,'D:/model/V53.3/Tools')
from core533 import *
from sleeve12 import points,mesh
import hits533 as h
rr.load(U/'all4.blend');sc=next(s for s in B.scenes if s['trial']=='S1');ob=ids(sc);o=ob['0943']
def sample(k):
 m=mesh(ob[k]);q=points(m)*.001;m.calc_loop_triangles()
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return q,f,h.BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)
for l1,l2,l3,l4 in [(5.02,9.12,4.64,3.96),(20,9.12,4.64,3.96),(5.02,20,4.64,3.96),(5.02,9.12,20,3.96),(5.02,9.12,4.64,20),(5.45,9.9,4.9,4.13),(5.3,9.8,4.86,4.03)]:
 for a,b,l in [(70,71,l1),(66,67,l2),(198,199,l3),(4,77,l4)]:
  for i in [a,b]:o.data.attributes['ks533_limit'].data[i].value=l*.001
 o.data.update();o.update_tag()
 fail=[]
 for f in [130,139,140,145,147,148,149,150,151,152,153,154,155,160]:
  activate(sc,f);x=h.hits(*sample('0937'),*sample('0940'))
  if x:fail.append([f,x])
 print(l1,l2,l3,l4,fail,flush=True)
