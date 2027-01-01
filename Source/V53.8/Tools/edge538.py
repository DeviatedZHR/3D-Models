import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx538 import *
import master538
s,oo,src=begin();master538.update(s,oo,src)
o=oo['0940']
p,f,_=indexed(o,C.evaluated_depsgraph_get())
q=np.load(T7/'K2_coat.npz')['p'][0]
for frame in (37,124,134,146,156,157):
 activate(s,frame);dg=C.evaluated_depsgraph_get()
 v,t=geom(o,dg);vi,ti,m=indexed(o,dg)
 h=selfcheck(tree(v,t),t)
 if len(h):
  h=h[np.linalg.norm(v[t[h[:,0]]][:,:,None]-v[t[h[:,1]]][:,None,:],axis=3).min((1,2))>.0005]
  ids=np.flatnonzero(np.isin(m,t[h].ravel()))
  print(frame,ids,'delta',k.lens(q[ids]-p[ids]).round(2),flush=True)
  if frame>=124:print(np.c_[ids,q[ids],p[ids],vi[ids]].round(1).tolist(),flush=True)

