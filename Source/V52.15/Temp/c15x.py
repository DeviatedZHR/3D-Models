from pathlib import Path
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd().parent/'V52.14/Tools'))
from core14 import *
rr.load(P)
s=next(s for s in B.scenes if s['trial']=='A2');activate(s,0);ob=ids(s)
from sleeve12 import points,mesh
import hits14 as hh

for n in ['0000','0937','0938','0939','0940','0943','0954','0958','0972','0974','Dress']:
 o=ob[n];m=o.data
 p=points(m);q=points(mesh(o));attr=m.attributes.get('pin50_2')
 pins=np.array([e.value for e in attr.data]) if attr else np.zeros(len(p))
 print(n,len(p),len(q),'pin',np.count_nonzero(pins),'keys',len(m.shape_keys.key_blocks) if m.shape_keys else 0,'err',np.max(abs(p-q))if len(p)==len(q) else 'none','world',np.max(abs(np.asarray(o.matrix_world)-np.eye(4))), 'mods',[(mod.type,mod.name)for mod in o.modifiers],flush=True)
 print('bbox',p.min(0).round(1),p.max(0).round(1))

