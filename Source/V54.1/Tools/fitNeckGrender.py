from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from renders541 import *
import fitNeck
label=sys.argv[-1]
s,o=load541('B1',out)
if label!='before':fitNeck.apply(s,o)
import fitNeckG;fitNeckG.apply(s,o)
C.view_layer.update()
prep(s);s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for k,a,c,l,h in [('focus',39,(-54,-61,1353),247,40),('mirror',-39,(54,-61,1353),247,40),('open',39,(0,-30,1350),443,40),('front',0,(0,-67,1350),350,13),('high',58,(-83,-55,1335),270,43)]:
 shot(s,ROOT541/f'Temp/fitNeck{label}{k}.webp',171,a,c,l,(788,550),5,h)

