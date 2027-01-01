import sys,json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parent/'V52.12/Tools'))
from core12 import *
r=Path('../V52.12')
s=dict(np.load(r/'Temp/T1.npz'));labels=s['ids'][s['part']]
film=np.load(r/'Temp/filmT1.npy',mmap_mode='r')
tris=np.load(r/'Temp/trisT1.npy',mmap_mode='r')
hits=json.loads((r/'Audit/fullhits.json').read_text('utf8'))['models']['T1']
def part(n):
 ix=np.flatnonzero(labels==n);f=np.flatnonzero(labels[tris[0,:,0]]==n)
 return film[:,ix[0]:1+ix[-1]],tris[:,f[0]:1+f[-1]]-ix[0]
v,f=part('0940')
def edges(f): return np.unique(np.sort(np.concatenate([f[:,mask]for mask in [(0,1),(1,2),(2,0)]]),axis=1),axis=0)
def dist(v,e):return np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
from mathutils.bvhtree import BVHTree
def tree(v,f):return BVHTree.FromPolygons((v*.001).tolist(),f.tolist(),all_triangles=True)
def hit(p,t,q=None,s=None):
 a=tree(p,t)
 if q is None:q=p;s=t;b=a
 else:b=tree(q,s)
 j=np.asarray(a.overlap(b),dtype='i').reshape((-1,2))
 if b is a:
  j=j[j[:,0]<j[:,1]]
  j=j[~(t[j[:,0],:,None]==s[j[:,1],None,:]).any((1,2))]
 if len(j):j=j[np.linalg.norm(p[t[j[:,0]]][:,:,None]-q[s[j[:,1]]][:,None,:],axis=3).min((1,2))>.002]
 return j

sys.path.insert(0,'Tools')
import coat13
from sleeve12 import mesh,points
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc)
print(coat13.apply(sc,ob),flush=True)
def surf(n):
 m=mesh(ob[n]);m.calc_loop_triangles()
 q=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',q.ravel())
 return points(m),q
activate(sc,0)
a,b=surf('0940');e=edges(b);activate(sc,1);p=points(mesh(ob['0940']));x,y,z=p[e].mean(1).T;l=dist(p,e)
print('shape offset F0/F1',np.linalg.norm(a-v[0],axis=1).max(),np.linalg.norm(p-v[1],axis=1).max(),flush=True)
idx=(z>=680)&(z<1070)&(abs(x)<=240)&(l>2.)
ix=(z>=1150)&(z<1390)&(abs(x)>=70)&(abs(x)<=200)&(l>2.)
seams=json.loads(Path('../V52.12/Audit/seams11.json').read_bytes())

for i in (160,162):
 activate(sc,i);q,g=surf('0940');a,b=surf('0972')
 r=dist(q,e)/np.maximum(l,.0001)
 for m in np.argsort(r*idx)[::-1][:6]:print(i,e[m],p[e[m]].mean(0).round(),q[e[m]].mean(0).round(),r[m])
 j=hit(q,g,a,b)
 if len(j):
  h=np.unique(g[j[:,0]]);print('hit',h,p[h].min(0),p[h].max(0),q[h].min(0),q[h].max(0))
  for j in [0.,.25,.5,.65,.7,.8,.85,.9]:
   new=v[i]+(q-v[i])*j
   print(j,len(hit(new,g,a,b)),round(float((dist(new,e)/np.maximum(.0001,l))[idx].max()),4))

