from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
d=np.load(D.parent/'V53.4/Temp/result.npz')
p=np.load(D/'Temp/body.npy');f=d['f']
b=BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
pairs=np.array([(i,j) for i,j in b.overlap(b) if i<j and not set(f[i]).intersection(f[j])],int).reshape(-1,2)
print('SELF INTERSECTION PAIRS',len(pairs))
for i,j in pairs[:8]:print(i,j,f[i],f[j],p[f[i]].mean(0).round(1),p[f[j]].mean(0).round(1))

import json,hashlib
dst=D/'Audit'/'thigh.json'
a=json.loads(dst.read_text(encoding='utf-8'))
assert hashlib.sha256(p.tobytes()).hexdigest()==a['array_sha256']
a['static_bvh']=dict(method='Blender mathutils BVHTree, static entire mesh, non-adjacent triangle pairs excluding common vertices',pairs=int(len(pairs)))
dst.write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding='utf-8')

