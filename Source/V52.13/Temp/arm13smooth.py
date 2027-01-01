import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.12/Tools')]
from core12 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc);ar=rigof(sc)
import sleeve12 as sl
import sleeve13 as s
s.apply(sc,ob)
from mathutils.bvhtree import BVHTree
def read(n):
 m=sl.mesh(ob[n]);m.calc_loop_triangles();p=sl.points(m)
 q=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',q.ravel())
 return p,q
def tree(v,f):return BVHTree.FromPolygons((v*.001).tolist(),f.tolist(),all_triangles=True)
def count(p,f,b):
 a=tree(p,f);j=np.array(a.overlap(a),'i').reshape((-1,2));j=j[j[:,0]<j[:,1]]
 u,w=f[j[:,0]],f[j[:,1]]
 return ((sl.lengths(p[u][:,:,None,:]-p[w][:,None,:,:]).min((1,2))>.002).sum(),len(a.overlap(b)))
for i in [13,37,118,120,123,130]:
 activate(sc,i)
 skin=tree(*read('0972'))
 for n,sg in [('0938',1),('0939',-1)]:
  p,f=read(n);rest=s.coords(ob[n].data.vertices)
  if count(p,f,skin)[0]==0:continue
  m=ob[n].data;idkey=np.unique(np.round(rest,2),axis=0,return_inverse=True)[1].ravel()
  e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
  ii,jj=np.unique(np.sort(idkey[e],axis=1),axis=0).T
  k=len(np.unique(idkey));dd=np.bincount(np.r_[ii,jj],minlength=k)
  l,x,y,R=s.chart(rest,sg)
  if i==13:w=s.smooth((30.-abs(l-60.))/20.)*s.smooth((-x-16.)/10)*s.smooth((y-14.)/21.)
  if i==37:w=s.smooth((115.-abs(l-143.))/36.)*s.smooth((x-6.)/17.)*s.smooth((24.-y)/15.)
  if i in (118,120):w=np.maximum(s.smooth((80.-abs(l-205.))/34.)*s.smooth((9.-y)/24.),s.smooth((36.-abs(l-90.))/13.)*s.smooth((-x-8.)/16.))
  print('start',i,n,'initial',count(p,f,skin),flush=True)
  def smooth(q):
   h=np.zeros((k,3));h[idkey]=q;dx=h[jj]-h[ii]
   res=np.stack([np.bincount(ii,g,minlength=k)-np.bincount(jj,g,minlength=k)for g in dx.T],1)/np.maximum(1.,dd[:,None])
   return q+res[idkey]*w[:,None]*.56
  q=p
  for step in range(20):
   q=smooth(q)
   if step in [0,1,2,3,5,7,11,19]:print(step,count(q,f,skin),sl.lengths(q-p).max().round(1))

