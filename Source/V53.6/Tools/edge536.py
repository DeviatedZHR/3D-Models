import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
sc,t,oo=start();modify(sc,oo,False)
o=oo['0940'];track(o)
key=o.shape_key_add(name='edge',from_mix=False);key.value=1.
v=np.empty((len(o.data.vertices),3),'f');key.data.foreach_get('co',v.ravel())
s=np.arange(-1.4,1.5,.35)
g1=[147,141,149,150];g2=[2502,2500,2505]
d=np.zeros((3,len(s),2),int);v0=v.copy()
for f in [0,171,124,130,134,136,137,138,140,142,144,146,155,156,157]:
 activate(sc,f)
 for a in range(3):
  for h,am in enumerate(s):
   p=v0.copy();p[g1+g2,a]+=am*.001
   key.data.foreach_set('co',p.ravel());o.data.update();C.view_layer.update()
   P,T,mp=indexed(o,C.evaluated_depsgraph_get())
   g=tree(P,T);z=selfcheck(g,T)
   l=(P[T[z[:,0]],0].mean(1)<0).sum();d[a,h]+=(l,len(z)-l)
 if f in [130,140,157]:print(f,d.tolist(),flush=True)
