import numpy as np,sys,os
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent;q=p.parent/'Drape/Scratch'
d=np.load(q/'mesh.npz')
X={n:np.load(q/f'{n}.npy',mmap_mode='r') for n in [844,848,948,949,950,957,940,946]}
T={n:d[f'i{n}'].tolist()for n in X}
def tree(k,x):return BVHTree.FromPolygons(x.tolist(),T[k],all_triangles=True)
Y={n:x.copy() for n,x in X.items()if n in [948,940,946]}
data=np.load(p.parent/'Drape/final.npz')
for n in [940,946]:Y[n]+=data['Game_%04d'%n]
cand=np.load(p/'tie.npy')if (p/'tie.npy').exists() else np.zeros_like(Y[948])
rows=[]
for f in range(1048,1071):
 i=f-701
 a=Y[948][i];b=a+cand[i]
 ta,tb=tree(948,a),tree(948,b)
 row=[f]
 for k in [844,848,940,946,949,950,957]:
  t=tree(k,Y.get(k,X[k])[i])
  row.append('%s:%d>%d'%(k,len(ta.overlap(t)),len(tb.overlap(t))))
 rows.append(row)
 if any(not z.endswith(':0>0') for z in row[1:3]) or np.max(abs(cand[i]))>.00001:print(*row,flush=True)

import json
(p/"tie-contacts.json").write_text(json.dumps(rows,indent=2),"utf8")
