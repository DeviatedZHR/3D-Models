from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd().parent/'V52.12/Tools'));from core12 import *;rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc)

for n in ['0937','0943','Metal']:
 o=ob[n];m=o.data
 print(n,[v.name for v in o.vertex_groups if any(w.group==v.index and w.weight>.0001 for x in m.vertices for w in x.groups)])
 print(n,[(s.name,s.data_type)for s in m.attributes][:25])
 if n=='0937':
  for i in [666,751,6,7,11,14,43,45,48,152,271,276,283,310,311,442,451,489,490,927]:
   print(i,[(o.vertex_groups[j.group].name,round(j.weight,3)) for j in m.vertices[i].groups if j.weight>0])
 if m.shape_keys:
  for f in [0,1,37,130,150]:
   activate(sc,f);print(f,[round(h.value,3)for h in m.shape_keys.key_blocks])

