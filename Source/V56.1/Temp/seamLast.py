import json,numpy as np
from mathutils.bvhtree import BVHTree as BV
from pathlib import Path
base=Path(__file__).resolve().parent
a=dict(np.load(base/'seamComp.npz'))
frames=sorted(int(k[4:])for k in a if k.startswith('0940') and k[4:].isdigit())
keys=['0938','0939','0940','0943','0937','0972','Dress']
tri={k:a[k+'t']for k in keys}
rows=[]
for f in frames:
 v={k:a[k+str(f)]for k in keys}
 trees={k:BV.FromPolygons(x.tolist(),tri[k].tolist(),all_triangles=True)for k,x in v.items()}
 anchors=[sum(trees[k].find_nearest(p)[3]<1e-6 for p in v['0943'])for k in keys[:3]]
 hits={}
 for k in keys[:3]:
  for l in ['0943','0972','Dress']+(['0940','0937'] if k!='0940' else []):
   pairs=trees[k].overlap(trees[l])
   if l=='0943':pairs=[(i,j)for i,j in pairs if np.linalg.norm(v[k][tri[k][i]][:,None]-v[l][tri[l][j]][None],axis=-1).min()>1.e-6]
   if pairs:hits[k+'/'+l]=len(pairs)
 if hits or anchors!=[33,35,97]:print(f,hits,anchors,flush=True)
 rows.append(dict(f=f,hits=hits,anchors=anchors))
print('frames',len(rows))
(base.parent/'Audit/seam-latest.json').write_text(json.dumps({'basis':'T3 in-memory, R1 seam and overlap, fixed F354 triangles','frames':rows},indent=1),'utf8')

