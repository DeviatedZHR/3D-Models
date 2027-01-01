import sys
sys.path.insert(0,'Tools')
from core12 import *
rr.load(P)
print([(o.name,o.get('VioletSky'),o.get('StudioBacklight'),[s.name for s in o.users_scene]) for o in B.objects if 'VioletSky' in o])
for ma in B.materials:
 nt=ma.node_tree
 if nt and nt.animation_data:
  for d in nt.animation_data.drivers:
   for v in d.driver.variables:
    for t in v.targets:
     print(t.id, t.data_path,nt.path_resolve(d.data_path))
