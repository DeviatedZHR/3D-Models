import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio535 import *
bpy.ops.wm.open_mainfile(filepath=str(target535),load_ui=False)
out=target535.parents[1]/'Review';engine()
a,b=[next(s for s in B.scenes if s.get('trial')==n)for n in ['T1','S1']]
details=[(171,0,(0,-12,1320),426,(824,610)),(171,52,(0,0,1030),630,(824,690)),(171,22,(0,-13,500),490,(824,660)),(37,0,(0,0,1345),842,(844,780)),(130,320,(0,-70,1305),665,(844,754)),(140,38,(0,0,855),1830,(700,1000)),(150,-48,(0,-75,838),1810,(700,1000)),(160,53,(0,-104,706),1610,(894,1000)),(162,318,(0,-123,706),1610,(894,1000))]
for sc in [a,b]:
 n=sc['trial']
 for angle in ([] if 'retry' in sys.argv else range(0,360,45)):
  shot(sc,out/(n+'-w'+str(angle)+'.webp'),171,angle,(0,-10,854),1810,(686,1152),9)
 for j,(f,angle,ctr,h,res) in enumerate(details):
  if 'retry' in sys.argv and j<7:continue
  shot(sc,out/(n+'-d'+str(j)+'.webp'),f,angle,ctr,h,res,9)
 sc.render.use_persistent_data=False
