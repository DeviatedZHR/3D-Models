import sys,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R.parent/'V53.16/Tools'));import b16
d=np.load(T/'cuffCache.npz')
for s1,s2,s3 in [('0938','0941','0935'),('0939','0942','0936')]:
 for i in [171,37,130]:
  tris={k:b16.tree(d[k][i],d[k+'f'])for k in (s1,s2,s3)}
  for k in (s1,s3):
   x=np.asarray(b16.hits(tris[k],tris[s2]))
   if not len(x):continue
   z=np.unique(d[s2+'f'][x[:,1]]);w=np.unique(d[k+'f'][x[:,0]])
   print(k,i,'on cuff',z.tolist(),'on sleeve',w.tolist(),flush=True)
   p=d[k][i,w]
   print('min max',p.min(0),p.max(0))
