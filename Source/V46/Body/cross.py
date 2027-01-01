from pathlib import Path
import json,sys,bpy,numpy as np
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
name=sys.argv[-1] if '--'in sys.argv else 'sample_vertices'
samples=np.load(P/(name+'.npz'));f=samples['faces'];v=samples['rest']
region=np.load(P/'support.npz')['region']
parts=np.rint(region[f].mean(1)).astype(int)
record={}
def inspect(x):
 t=BVHTree.FromPolygons(x,f,all_triangles=True)
 collisions=np.array([(i,j) for i,j in t.overlap(t)if i<j and not any(a in f[j]for a in f[i])],int)
 count=len(collisions)
 from collections import Counter
 groups=Counter(tuple(sorted([int(parts[i]),int(parts[j])])) for i,j in collisions)
 return dict(pairs=count,parts={str(k):n for k,n in groups.items()})
for c in samples.files:
 if c=='faces':continue
 record[c]=[inspect(x)for x in ([v]if c=='rest'else samples[c])]
 print(c,[d['pairs']for d in record[c]],flush=True)
(P/(name+'_cross.json')).write_text(json.dumps(record,indent=1),'utf8')
