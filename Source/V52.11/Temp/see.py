import sys,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parent/'V52.10/Tools'))
sys.dont_write_bytecode=True
from core10 import *
rr.load(P)
a=B.scenes[0];sc=B.scenes[-1];activate(sc,1)
print(sc.name)
ar=rigof(sc)
for b in ar.data.bones:
 if b.name.endswith('.R')or 'Finger' in b.name or 'Hair' in b.name or 'Silk' in b.name:continue
 print(b.name,b.parent.name if b.parent else '-',np.round(np.array(b.head_local)*1000,1),np.round(np.array(b.tail_local)*1000,1),int(b.use_connect))
for n,o in sorted(ids(sc).items()):
 m=o.data
 x=morph10.coords(m.vertices);a0=morph10.coords(ids(a)[n].data.vertices)
 delta=np.linalg.norm(x-a0,axis=1)
 gr=set(o.vertex_groups[g.group].name for v in m.vertices for g in v.groups if g.weight>.01)
 if delta.max()>.01 or n in ['Dress','0940']:
  print(n,len(x),x.min(0).astype(int),x.max(0).astype(int),round(delta.max(),2),','.join(sorted(b for b in gr if not b.endswith('.R')and 'Finger' not in b))[:230])
print([(o.name,[(k.name,k.value)for k in o.data.shape_keys.key_blocks][:12])for n,o in ids(sc).items()if o.data.shape_keys and n in ['0972','0940','Dress','0937']])
