from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd().parent/'V52.12/Tools'));from core12 import *;rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc)
for n in ['0937','0943','0974']:
 o=ob[n];print(n,[(j.type,j.name)for j in o.modifiers],[(h.name,h.value)for h in o.data.shape_keys.key_blocks])
 for jj in o.modifiers:
  if jj.type=='NODES':print('nodes',jj.node_group.name,[(n.name,n.type)for n in jj.node_group.nodes][:8])

