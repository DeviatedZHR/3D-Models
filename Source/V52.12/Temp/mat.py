import sys
sys.path.insert(0,'Tools')
from core12 import *
for path in [Q,P]:
 rr.load(path)
 print([(s.name,dict((k,s[k]) for k in ['VioletSky'] if k in s))for s in B.scenes])
 for m in B.materials:
  nt=m.node_tree
  if nt and nt.animation_data:
   for d in nt.animation_data.drivers:
    for v in d.driver.variables:
     for t in v.targets:
      if 'Sky' in t.data_path:print(t.id_type,t.id,t.data_path,nt.path_resolve(d.data_path),flush=True)

