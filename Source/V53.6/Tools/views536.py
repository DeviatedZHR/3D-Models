import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx536 import *
from studio535 import *
bpy.ops.wm.open_mainfile(filepath=str(P6),load_ui=False)
out=P6.parents[1]/'Review';engine()
a,b=[next(s for s in B.scenes if s.get('trial')==n)for n in ['U1','T1']]
details=[(171,0,(0,-12,1320),426,(824,610)),(171,52,(0,0,1030),630,(824,690)),(171,22,(0,-13,500),490,(824,660)),(37,0,(0,0,1345),842,(844,780)),(130,320,(0,-70,1305),665,(844,754)),(140,38,(0,0,855),1830,(700,1000)),(150,-48,(0,-75,838),1810,(700,1000)),(160,53,(0,-104,706),1610,(894,1000)),(162,318,(0,-123,706),1610,(894,1000))]
details+=[(148,225,(-125,8,1110),352,(858,697)),(37,180,(0,16,1317),510,(888,689)),(163,-44,(0,-156,697),540,(848,624)),(171,90,(0,-15,1200),563,(762,827)),(171,0,(0,0,357),687,(722,904))]
details+=[(132,135,(141,14,1274),394,(844,684)),(134,225,(-150,9,1274),394,(844,684)),(37,25,(0,0,1310),485,(834,624))]
for sc in [a,b]:
 n=sc['trial']
 for angle in ([] if 'retry' in sys.argv else (range(0,360,45) if sc==a else [])):
  shot(sc,out/(n+'-w'+str(angle)+'.webp'),171,angle,(0,-10,854),1810,(686,1152),9)
 for j,(f,angle,ctr,h,res) in enumerate(details):
  if (sc==b and j<9) or ('retry' in sys.argv and j<9):continue
  shot(sc,out/(n+'-d'+str(j)+'.webp'),f,angle,ctr,h,res,9)
 sc.render.use_persistent_data=False
