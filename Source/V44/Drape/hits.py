from mathutils.bvhtree import BVHTree
import sys,os,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base import *
which=sys.argv[-1]
pairs=[(k,j)for k in [844,848,938,939,941,942,849,850]for j in Cl]+[(k,j)for k in [941,942,938,939] for j in [951,952,953]]+[(k,j)for k in [844,848] for j in [849,850]]
pairs+=[(k,j)for k in [848,844]for j in [951,952,953]]+[(941,848),(942,844),(941,955),(942,956),(951,944),(951,940)]
pairs+=[(940,944),(940,946),(944,946),(848,948),(844,948),(951,946),(952,940),(953,940)]
un=sorted(set(sum(([a,b] for a,b in pairs),[])))
I0={}
for n in un:
 t=I[n]
 if n in H:t=t[H[n][t].sum(axis=1)>=2]
 I0[n]=t.tolist()
cw={} if which=='ref' else dict(np.load((S if which=='candidate2'else base)/(which+'.npz')))
if which=='final' and Path('../Bind/tie.npy').is_file():cw['Game_0948']=np.load('../Bind/tie.npy')
rows=[]
for i,f in enumerate(frames):
 tree={}
 for n in un:
  k='Game_%04d'%n
  x=A[n][i]+(cw[k][i] if k in cw else 0)
  tree[n]=BVHTree.FromPolygons(x.tolist(),I0[n],all_triangles=True)
 rows.append([f]+[len(tree[a].overlap(tree[b])) for a,b in pairs])
with ((S if which=='candidate2'else base)/(which+'_hits.csv')).open('w',newline='') as fp:
 w=csv.writer(fp)
 w.writerow(['frame']+['%d_%d'%(a,b) for a,b in pairs]);w.writerows(rows)
print('done',which)
