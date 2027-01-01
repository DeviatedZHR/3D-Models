import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.12/Tools')]
from core12 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc);ar=rigof(sc)
import sleeve12 as sl

from mathutils.bvhtree import BVHTree
import sleeve13 as s
import arm13
arm13.apply(sc,ob)
record=s.apply(sc,ob)
if 'shift' in sys.argv:
 for n in ['0938','0939']:
  m=ob[n].data
  for d in m.shape_keys.animation_data.drivers:
   if '肘窝' in d.data_path:
    print(d.driver.expression)
    d.driver.expression=d.driver.expression.replace('(wZ-eZ-0.027)/0.051','(wZ-eZ+0.044)/0.122')
for o in record.values():o.pop('midpoint_edges',None)
print(record,flush=True)
allnames=['0938','0939','0972','0937','0940','0943','0974','0958','0954','0000','0941','0942','0955','0956','0935','0936']
def surf(n):
 m=sl.mesh(ob[n]);m.calc_loop_triangles();p=sl.points(m)
 q=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',q.ravel())
 return p,q
def tree(v,f):return BVHTree.FromPolygons((v*.001).tolist(),f.tolist(),all_triangles=True)
def count(k,l):
 p,f,a=mesh[k];q,g,b=mesh[l]
 j=np.array(a.overlap(b),'i').reshape((-1,2))
 if k==l:j=j[j[:,0]<j[:,1]]
 if not len(j):return 0
 u,w=f[j[:,0]],g[j[:,1]]
 z=sl.lengths(p[u][:,:,None,:]-q[w][:,None,:,:]).min((1,2))>.002
 if i in [117,118,34,35] and ('info'in sys.argv) and l!='0956' and z.any():
  for x in [u[z],w[z]]:
   v0=np.unique(x)
   g=s.coords(ob[k if x.max()<1194 else l].data.vertices)[v0];xx=np.stack(s.chart(g,1 if k=='0938' else -1)[:3],1)
   print('at',i,k,l,v0[:12],xx.min(0).round().astype(int),xx.max(0).round().astype(int))
 return int(z.sum())
result={}
samples=[0,1,13,25,37,85,34,35,117,118,120,123,126,130,140,150,160]
if 'all' in sys.argv:samples=list(range(171))
positions={}
for i in samples:
 activate(sc,i);mesh={}
 for n in allnames:
  p,f=surf(n);mesh[n]=(p,f,tree(p,f))
 if i==0:
  for n,(p,f,t) in mesh.items():positions[n+'f']=f;positions[n+'p']=[]
 for n,(p,f,t)in mesh.items():positions[n+'p'].append(p)
 d={}
 for n,sg in [('0938','L'),('0939','R')]:
  for m in [n,'0972','0940','0937','0958','0954','0000','0941','0942','0955','0956','0935','0936']:
   k=count(n,m)
   if k:d[sg+m]=k
 if i in [0,1,37,120,130,150,160] or 'all'not in sys.argv:print(i,d,flush=True)
 result[i]=d
np.savez('Temp/arm13tmp.npz',frames=samples,**positions)
Path('Temp/arm13hits.json').write_text(json.dumps(result))
