from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base5310 import *
import render538 as rr,seam539,shutil
rr.dst=O10
rr.detail.extend([(37,39,(120,-95,1317),310,(792,616)),(37,-39,(-120,-95,1317),310,(792,616)),(150,90,(0,-195,561),575,(820,650)),(160,90,(0,-172,548),549,(866,690)),(37,-72,(-130,-71,1318),410,(792,616)),(171,-129,(0,-5,1210),593,(856,708)),(160,-100,(0,-138,504),555,(878,684)),(160,126,(0,-164,523),530,(838,642)),(171,35,(0,-55,1198),619,(930,845)),(85,30,(0,-43,1326),861,(803,818)),(150,142,(0,-58,512),516,(851,667)),(0,64,(0,-41,1220),517,(780,743))])
label=sys.argv[-1]
sc,oo,src=original() if label=='W2'else begin(p10,'X1')
rr.engine()
(A10/('visibility'+label+'.json')).write_text(json.dumps(seam539.ray_test(sc,oo)))
indices=[0,26,1,12,21,2,11,18,23,24,27,25,14,16,17,6,9,28,29,30,31,32,33,34]+[100+a for a in range(0,360,45)]
for i in indices:
 src=O9/('W2-d%d.webp'%i)
 if label=='W2' and src.is_file():
  shutil.copyfile(src,O10/src.name);continue
 rr.render(sc,label,[i])

