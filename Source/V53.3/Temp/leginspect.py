from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root.parent/'V53.2/Tools'),str(root/'Tools')]
sys.dont_write_bytecode=True
from core532 import *
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,0)
ob=ids(sc)
for n in ['0972','0959','0960','0965','0966']:
 o=ob[n]
 print(n, np.asarray(o.matrix_world),[(m.name,m.type) for m in o.modifiers], len(o.data.vertices), [(k.name,round(k.value,3)) for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None)
 u=morph10.coords(o.data.vertices);v=morph10.coords(o.evaluated_get(C.evaluated_depsgraph_get()).data.vertices)
 print(np.linalg.norm(v-u,axis=1).max(),u.min(0),u.max(0), np.linalg.norm((v-u)[u[:,2]<790],axis=1).max())
