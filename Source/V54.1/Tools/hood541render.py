from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from renders541 import *
import hood541
s,o=load541('B1',out);label=sys.argv[-1]
if 'old' not in label:hood541.apply(s,o);C.view_layer.update()
prep(s);s.render.image_settings.file_format='PNG';s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1
for a,h in [(90,65),(80,80),(66,72),(105,65)]:
 shot(s,ROOT541/f'Temp/hood{label}{a}.png',171,a,(0,86,1350),196,(515,620),3,h)
